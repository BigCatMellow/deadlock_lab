# Claim classification rubric (frozen before rating)

Give each claim exactly one class for the kind of statement it is. Do not judge whether it is true; you are not verifying it.

- `mechanic`: describes what a game object (hero, item, ability) does. It could be checked against the in-game tooltip or behavior, regardless of anyone's opinion.
- `patch-value`: states a specific number or limit that belongs to the game itself (damage, cost, duration). A threshold made up by the app is not a game number.
- `empirical`: reports a measured result from data (rates, counts, studies).
- `editorial`: advice or judgement about what a player should do or buy, or a category or label the authors chose.
- `hypothesis`: a general strategic or causal claim about what works, stated as if testable, without evidence attached.
- `unknown`: cannot tell from the text.

Output one line per claim: `id,class,confidence(1-3),short reason`.
