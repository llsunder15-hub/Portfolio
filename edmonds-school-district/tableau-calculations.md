# Selected Tableau calculated fields

These formulas were extracted from the project workbook. The workbook and raw family survey data are not included.

## Extreme Response

```
IF [Pivot Field Values] = 1 OR [Pivot Field Values] = 5 THEN 1
ELSEIF [Pivot Field Values] >= 2 AND [Pivot Field Values] <= 4 THEN 0
END
```

## Response Category

```
IF [Pivot Field Values] = 1 THEN "Strongly Disagree"
ELSEIF [Pivot Field Values] = 5 THEN "Strongly Agree"
ELSEIF [Pivot Field Values] >= 2 AND [Pivot Field Values] <= 4 THEN "Middle Response"
ELSEIF [Pivot Field Values] = 9 THEN "I don't know"
ELSE "Missing"
END
```

## Percent Extreme

```
AVG([Extreme Response])
```

## School Level

```
IF CONTAINS([School Name], "Elementary") THEN "Elementary"
ELSEIF CONTAINS([School Name], "Middle") THEN "Middle"
ELSEIF CONTAINS([School Name], "High") THEN "High"
ELSEIF CONTAINS([School Name], "K-8") THEN "Other"
ELSEIF CONTAINS([School Name], "K-12") THEN "Other"
ELSEIF CONTAINS([School Name], "Early Childhood") THEN "Other"
ELSE "Other/Unknown"
END
```

## %ofStronglyDisagree

```
SUM(IF [Pivot Field Values] = 1 THEN 1 ELSE 0 END)
/
COUNT([Pivot Field Values])
```

## %ofModerate

```
SUM(IF [Pivot Field Values] = 2 OR [Pivot Field Values] = 3 OR [Pivot Field Values] = 4 THEN 1 ELSE 0 END)
/
COUNT([Pivot Field Values])
```

## %ofStronglyAgree

```
SUM(IF [Pivot Field Values] = 5 THEN 1 ELSE 0 END)
/
COUNT([Pivot Field Values])
```

## Strongly Agree Responses

```
SUM(IF [Pivot Field Values] = 5 THEN 1 ELSE 0 END)
/
SUM(IF [Pivot Field Values] = 1 OR [Pivot Field Values] = 5 THEN 1 ELSE 0 END)
```

## Strongly Disagree Responses

```
SUM(IF [Pivot Field Values] = 1 THEN 1 ELSE 0 END)
/
SUM(IF [Pivot Field Values] = 1 OR [Pivot Field Values] = 5 THEN 1 ELSE 0 END)
```
