# Common-name test, round 2 (Gemini 3.5 Flash-Lite, self-search, 60 questions; formula strings by the model vs by code)

| Check | fixed | fixed + code builds formulas |
|---|---|---|
| Right value for the named form | 54/60 | 60/60 |
| False 'not found' (the form exists) | 6/60 | 0/60 |
| Wrong form's value given as the named form | 0/60 | 0/60 |
| Search used a wrong formula string | 5/60 | 1/60 |

Questions dropped because that form is not in Alexandria: 0.
