/** Request/response contracts for the authenticated FastAPI boundary.
 * User identity and all nutrition context are derived by the server.
 */
export type MealOccasion = "breakfast" | "lunch" | "dinner" | "snack";

export interface RecommendationRequest {
  localDate: string;
  timeZone: string;
  occasion: MealOccasion;
  dietaryPreferences?: string[];
  portionPreference?: "small" | "regular" | "large";
}

export interface ApiErrorBody {
  code: string;
  message: string;
  request_id?: string;
}

export interface RecommendationItem {
  foodId: string;
  name: string;
  caloriesKcal: number;
  proteinG: number;
  carbohydrateG: number;
  fatG: number;
  explanation: string;
}

export interface RecommendationResponse {
  status: "ready" | "no_target" | "no_eligible_candidates" | "fallback";
  modelVersion: string | null;
  recommendations: RecommendationItem[];
}
