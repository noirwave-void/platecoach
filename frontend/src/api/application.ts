import { createApiClient, type AccessTokenProvider } from './http.ts';

/** Uses the existing refreshed Supabase session provider; never sends owner IDs. */
export function applicationClient(getAccessToken: AccessTokenProvider, baseUrl = '/api', fetchImpl = fetch) {
  const client = createApiClient({ getAccessToken, baseUrl, fetchImpl });
  const post = (path: string, body: unknown, method = 'POST') => client.request(path, {method, body: JSON.stringify(body)});
  return {
    profile: () => client.request('/v1/profile'),
    saveProfile: (body: unknown) => post('/v1/profile', body, 'PUT'),
    goals: (date: string) => client.request(`/v1/goals?local_date=${encodeURIComponent(date)}`),
    saveGoals: (body: unknown) => post('/v1/goals', body),
    foods: (query: string) => client.request(`/v1/foods?q=${encodeURIComponent(query)}`),
    meals: (date: string) => client.request(`/v1/meals?local_date=${encodeURIComponent(date)}`),
    saveMeal: (body: unknown) => post('/v1/meals', body),
    daily: (date: string) => client.request(`/v1/nutrition/daily?local_date=${encodeURIComponent(date)}`),
    recommendations: (body: unknown) => post('/v1/recommendations', body),
    weights: () => client.request('/v1/weight-logs'),
    saveWeight: (body: unknown) => post('/v1/weight-logs', body),
    workouts: () => client.request('/v1/workouts'),
    saveWorkout: (body: unknown) => post('/v1/workouts', body),
    saveExercise: (session: string, body: unknown) => post(`/v1/workouts/${encodeURIComponent(session)}/exercises`, body),
    saveSet: (exercise: string, body: unknown) => post(`/v1/workout-exercises/${encodeURIComponent(exercise)}/sets`, body),
  };
}
