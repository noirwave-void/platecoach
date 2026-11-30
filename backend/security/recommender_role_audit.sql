\set ON_ERROR_STOP on
DO $audit$
DECLARE
  role_oid oid;
  missing text;
  protected_tables text[] := ARRAY[
    'public.weight_logs',
    'public.workout_sessions',
    'public.workout_exercises',
    'public.workout_sets'
  ];
BEGIN
  IF NOT (SELECT rolsuper FROM pg_roles WHERE rolname = current_user) THEN
    RAISE EXCEPTION 'Catalog audit must run as a local PostgreSQL superuser so role membership visibility is complete.';
  END IF;

  SELECT oid INTO role_oid FROM pg_roles WHERE rolname = 'platecoach_recommendation_reader';
  IF role_oid IS NULL THEN
    RAISE EXCEPTION 'Required recommender runtime role does not exist; security proof cannot pass.';
  END IF;

  IF EXISTS (
    SELECT 1 FROM pg_roles
    WHERE oid = role_oid AND (rolsuper OR rolbypassrls OR rolinherit OR rolcreaterole OR rolcreatedb OR rolreplication)
  ) THEN
    RAISE EXCEPTION 'Recommender role has an elevated role attribute.';
  END IF;

  IF EXISTS (SELECT 1 FROM pg_auth_members WHERE member = role_oid) THEN
    RAISE EXCEPTION 'Recommender role has membership in another role; indirect privilege inheritance/SET ROLE is prohibited.';
  END IF;

  IF EXISTS (
    SELECT 1 FROM pg_class c
    WHERE c.relowner = role_oid AND c.relkind IN ('r','p','v','m','f','S')
  ) OR EXISTS (SELECT 1 FROM pg_proc p WHERE p.proowner = role_oid)
    OR EXISTS (SELECT 1 FROM pg_namespace n WHERE n.nspowner = role_oid) THEN
    RAISE EXCEPTION 'Recommender role owns an application object or schema.';
  END IF;

  IF EXISTS (
    SELECT 1 FROM pg_namespace n
    WHERE n.nspname NOT IN ('pg_catalog','information_schema','pg_toast')
      AND has_schema_privilege(role_oid, n.oid, 'CREATE')
  ) THEN
    RAISE EXCEPTION 'Recommender role can create objects in an application schema.';
  END IF;

  FOREACH missing IN ARRAY protected_tables LOOP
    IF to_regclass(missing) IS NULL THEN
      RAISE EXCEPTION 'Required security-test relation % is absent; denied-query proof is incomplete.', missing;
    END IF;
  END LOOP;

  IF EXISTS (
    SELECT 1 FROM pg_class c
    JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE n.nspname NOT IN ('pg_catalog','information_schema','pg_toast')
      AND c.relkind IN ('r','p','v','m','f')
      AND (
        lower(n.nspname || '.' || c.relname) ~ '(workout|weight|recovery|fatigue|soreness|sleep)'
        OR c.oid = ANY(ARRAY[
          to_regclass('public.weight_logs')::oid,
          to_regclass('public.workout_sessions')::oid,
          to_regclass('public.workout_exercises')::oid,
          to_regclass('public.workout_sets')::oid
        ])
      )
      AND has_table_privilege(role_oid, c.oid, 'SELECT')
  ) THEN
    RAISE EXCEPTION 'Recommender role can SELECT a workout, weight, recovery, fatigue, soreness, or sleep relation.';
  END IF;

  IF EXISTS (
    SELECT 1 FROM pg_namespace n
    JOIN pg_proc p ON p.pronamespace = n.oid
    WHERE n.nspname NOT IN ('pg_catalog','information_schema')
      AND NOT (n.nspname = 'auth' AND p.proname = 'uid')
      AND NOT (NOT p.prosecdef AND (
        p.oid=to_regprocedure('platecoach_private.is_valid_iana_timezone(text)')
        OR p.oid=to_regprocedure('public.check_new_serving_reference()')
        OR EXISTS (SELECT 1 FROM pg_class v JOIN pg_rewrite rw ON rw.ev_class=v.oid
          JOIN pg_depend vd ON vd.classid='pg_rewrite'::regclass AND vd.objid=rw.oid
            AND vd.refclassid='pg_proc'::regclass AND vd.refobjid=p.oid
          WHERE platecoach_private.is_reviewed_monitoring_view(v.oid,'platecoach_recommendation_reader'))
        OR EXISTS (SELECT 1 FROM pg_depend d JOIN pg_extension e ON e.oid=d.refobjid
          WHERE d.classid='pg_proc'::regclass AND d.objid=p.oid
            AND d.deptype='e' AND e.extname='pgcrypto')
      ))
      AND has_function_privilege(role_oid, p.oid, 'EXECUTE')
  ) THEN
    RAISE EXCEPTION 'Recommender role can execute an application function/RPC other than auth.uid(); review for indirect data access.';
  END IF;

  IF EXISTS (
    WITH RECURSIVE view_edges(root_oid, dependency_oid, path) AS (
      SELECT v.oid, d.refobjid, ARRAY[v.oid, d.refobjid]
      FROM pg_class v
      JOIN pg_rewrite rw ON rw.ev_class = v.oid
      JOIN pg_depend d ON d.classid = 'pg_rewrite'::regclass
        AND d.objid = rw.oid AND d.refclassid = 'pg_class'::regclass
      WHERE v.relkind = 'v' AND d.refobjid <> v.oid
      UNION ALL
      SELECT ve.root_oid, d.refobjid, ve.path || d.refobjid
      FROM view_edges ve
      JOIN pg_class nested ON nested.oid = ve.dependency_oid AND nested.relkind = 'v'
      JOIN pg_rewrite rw ON rw.ev_class = nested.oid
      JOIN pg_depend d ON d.classid = 'pg_rewrite'::regclass
        AND d.objid = rw.oid AND d.refclassid = 'pg_class'::regclass
      WHERE NOT d.refobjid = ANY(ve.path)
    )
    SELECT 1
    FROM view_edges ve
    JOIN pg_class root_view ON root_view.oid = ve.root_oid
    JOIN pg_class target ON target.oid = ve.dependency_oid
    JOIN pg_namespace target_schema ON target_schema.oid = target.relnamespace
    WHERE root_view.relkind = 'v'
      AND target.relkind IN ('r','p','v','m','f')
      AND lower(target_schema.nspname || '.' || target.relname) ~ '(workout|weight|recovery|fatigue|soreness|sleep)'
      AND has_table_privilege(role_oid, root_view.oid, 'SELECT')
  ) THEN
    RAISE EXCEPTION 'A readable view has a direct or nested dependency on workout/weight/recovery data.';
  END IF;

  IF EXISTS (
    SELECT 1
    FROM pg_class c
    JOIN pg_namespace n ON n.oid = c.relnamespace
    JOIN pg_attribute a ON a.attrelid = c.oid AND a.attname = 'user_id' AND NOT a.attisdropped
    WHERE c.relkind IN ('r','p')
      AND has_table_privilege(role_oid, c.oid, 'SELECT')
      AND (
        NOT c.relrowsecurity
        OR NOT EXISTS (
          SELECT 1 FROM pg_policies policy
          WHERE policy.schemaname = n.nspname
            AND policy.tablename = c.relname
            AND policy.cmd IN ('SELECT','ALL')
            AND (
              'public'::name = ANY(policy.roles)
              OR 'platecoach_recommendation_reader'::name = ANY(policy.roles)
            )
            AND coalesce(policy.qual, '') ILIKE '%auth.uid%'
        )
      )
  ) THEN
    RAISE EXCEPTION 'A readable user-owned table lacks an applicable auth.uid()-scoped RLS SELECT policy.';
  END IF;

  IF EXISTS (
    SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
    WHERE n.nspname NOT IN ('pg_catalog','information_schema','pg_toast') AND c.relkind = 'v'
      AND has_table_privilege(role_oid, c.oid, 'SELECT')
      AND NOT ('security_invoker=true' = ANY(coalesce(c.reloptions, ARRAY[]::text[])))
      AND NOT platecoach_private.is_reviewed_monitoring_view(c.oid,'platecoach_recommendation_reader')
  ) THEN
    RAISE EXCEPTION 'Recommender role can read a view that does not execute with security_invoker semantics.';
  END IF;
  RAISE NOTICE 'Catalog assertions passed for platecoach_recommendation_reader.';
END
$audit$;


