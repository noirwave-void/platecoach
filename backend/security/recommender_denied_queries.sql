\set ON_ERROR_STOP on
DO $denied$
DECLARE
  relation_name text;
  expected text[] := ARRAY[
    'public.weight_logs',
    'public.workout_sessions',
    'public.workout_exercises',
    'public.workout_sets'
  ];
BEGIN
  IF current_user <> 'platecoach_recommendation_reader' THEN
    RAISE EXCEPTION 'Denied-query test must connect as platecoach_recommendation_reader, got %.', current_user;
  END IF;

  FOREACH relation_name IN ARRAY expected LOOP
    IF to_regclass(relation_name) IS NULL THEN
      RAISE EXCEPTION 'Cannot prove denial because relation % is absent.', relation_name;
    END IF;
    BEGIN
      EXECUTE format('SELECT count(*) FROM %s', relation_name);
      RAISE EXCEPTION 'Unexpected SELECT access to protected relation %.', relation_name;
    EXCEPTION WHEN insufficient_privilege THEN
      RAISE NOTICE 'Denied as expected: %', relation_name;
    END;
  END LOOP;
END
$denied$;
