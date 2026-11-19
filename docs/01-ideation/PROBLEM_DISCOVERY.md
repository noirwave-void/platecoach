# Iteration 1A — Problem Discovery

**Date:** 2026-11-19  
**Status:** Complete as a structured discovery synthesis; empirical validation remains open.

## Work basis

This analysis uses the owner's authoritative product direction and the local repository inspection in `docs/00-project-overview/REPOSITORY_ASSESSMENT.md`. No external market research, competitor review, interviews, surveys, or dataset analysis were conducted in this iteration. Statements about user pain and existing alternatives below are hypotheses, not research findings.

## Problem to investigate

People who want to improve fitness but cannot access affordable personalized guidance may have difficulty turning nutrition, meal, training, recovery, and goal information into a suitable next action. A tracker can record inputs while leaving the user to interpret competing considerations: what fits today's remaining calories and macros, their preferences and restrictions, the meal occasion, recent training, and how they report feeling.

PlateCoach's proposed value is to connect those records and offer personalized, understandable food, training, or recovery suggestions. Whether this is a frequent, important, and underserved problem—and whether users would trust such suggestions—must be tested.

## Candidate user segments

These are segmentation hypotheses, not validated market segments. Do not narrow the intended audience to beginners.

1. **Self-directed fitness improvers:** people pursuing a goal without regular professional guidance; may need help joining daily choices to goals.
2. **Budget-constrained coaching seekers:** people who want personalized help but cannot afford ongoing trainer/nutritionist support; may prioritize accessible guidance and trust.
3. **Routine-oriented trackers:** people already recording food or exercise; may want less manual interpretation and better continuity across records.
4. **Returning or restarting exercisers:** people rebuilding consistency after a break; may need manageable plans and confidence about next steps.
5. **Goal-specific users:** people with distinct goals or dietary constraints (for example, muscle gain, fat loss, maintenance, vegetarian preferences); needs and risks may differ substantially.

Segment membership can overlap. Research should discover meaningful differences rather than treat these labels as established personas.

## Candidate pain points to validate

- Difficulty estimating or interpreting nutrition needs and remaining daily budget.
- Meal decisions that must fit both nutrition goals and preferences/restrictions.
- Uncertainty about how much or what to eat for a particular meal occasion; owner example: lunch can be more substantial while snacks and dinner tend lighter, without a fixed universal rule.
- Workout logs that do not translate into progression or a sensible next session.
- Uncertainty about whether to train, reduce effort, or rest when fatigue/soreness is self-reported.
- Fragmented records and repeated manual effort across food and training tools.
- Low confidence in generic or opaque automated recommendations.

These are interview prompts, not confirmed findings. Ask users for recent concrete examples, workarounds, consequences, and current tools.

## Value proposition hypothesis

PlateCoach could offer affordable, coherent coaching support by translating a user's recorded goals, food, nutrition budget, training, and reported recovery into explainable next-step suggestions, while keeping the user in control and distinguishing calculation from prediction.

## Core use cases to explore

1. Set a profile, fitness baseline, goals, dietary preferences, and restrictions.
2. Find foods, create a custom food, and log quantities in meals.
3. Review daily and historical calories/macros and progress.
4. Request meal/recipe choices that consider remaining calories/macros, goals, preferences, restrictions, history, feedback, and meal occasion; compare alternatives or portions and understand why they were suggested.
5. Record workouts, exercises, sets, reps, weights, duration, intensity, and perceived exertion; review progression.
6. Report fatigue, soreness, and recovery-related inputs; receive appropriately qualified training/rest suggestions.
7. See an integrated daily suggestion informed by nutrition and recent training, with adaptive behavior and feedback over time.

These use cases describe approved capability areas; their MVP priority and detailed flows remain undecided.

## Assumptions requiring validation

- Users experience the cross-domain decision problem often enough to value an integrated tool.
- Affordable personalized recommendations are more valuable than tracking alone for the target users.
- Users will provide sufficiently accurate meal/workout and subjective recovery inputs.
- Users understand and trust explanations, and will correct or rate recommendations.
- Appropriate food and interaction data can support useful recommendations, with safe fallbacks for sparse histories.
- Workout/recovery inputs can support useful, appropriately bounded suggestions without implying physiological measurement.
- Meal occasion and time-of-day context improve usefulness; users need configurable schedules and preferences.
- The product can deliver value while respecting privacy and keeping users in control.

## Unresolved questions

- Which user segments experience the problem most acutely, and what are their current alternatives and constraints?
- What does “affordable” mean to intended users? Is offline/local or low-connectivity use important?
- What evidence demonstrates that current tools fail to connect tracking to next actions?
- Which user outcome should define early success: logging consistency, decision confidence, goal adherence, usefulness ratings, or another measure?
- Which capabilities form a coherent first release, given that the entire capability set is approved but priority is not?
- What nutrition/calorie and safety boundaries, explanations, disclaimers, and professional-care escalations are needed?
- How should user schedules, meal occasions, and relative meal sizes be represented without rigid assumptions?
- What workout/recovery signals are feasible and responsibly interpretable?
- How should offline recommender Hit Rate@10 evidence, if still desired, relate to contextual in-product recommendation quality?
- What privacy, consent, retention, deletion, and security expectations do users have?

## Next iteration

**Iteration 1B — User segments and problem validation plan.** Prepare a research plan with segment screening criteria, research questions, interview/survey prompts, recruitment/sampling approach, evidence-capture method, and decision criteria. Do not select architecture or datasets, and do not implement the application.
