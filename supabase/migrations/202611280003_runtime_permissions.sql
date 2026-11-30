-- Runtime finding: recommendation impression checks call the timezone validator.
-- Grant only the invoker validator, without profile/workout/calculation access.
grant usage on schema platecoach_private to platecoach_recommendation_reader;
grant execute on function platecoach_private.is_valid_iana_timezone(text)
  to platecoach_recommendation_reader;
