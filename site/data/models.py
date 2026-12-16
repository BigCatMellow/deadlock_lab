"""Input contracts for the companion's game data, checked before anything is written to the database.
A change to the source data that breaks one of these stops the build with the record and field named."""
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator

Slug = Annotated[str, Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")]
Text = Annotated[str, Field(min_length=2, pattern=r"\S")]

class Ability(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: Slug
    name: Text
    effect: Text

class Stage(BaseModel):
    model_config = ConfigDict(extra="forbid")
    label: Text
    items: list[Slug] = Field(min_length=1)

class Hero(BaseModel):
    model_config = ConfigDict(extra="allow", strict=True)  # the companion keeps extra display fields the lab doesn't use
    id: Slug
    name: Text
    weapon: Text
    weaponClass: Text
    mag: Annotated[int, Field(gt=0, lt=1000)]
    ratio: Annotated[list[Annotated[int, Field(ge=0, le=100)]], Field(min_length=3, max_length=3)]
    role: Text
    tags: list[Text]
    abilities: Annotated[list[Ability], Field(min_length=4, max_length=4)]
    loop: Text
    counter: Text
    stages: Annotated[list[Stage], Field(min_length=1)]
    url: Annotated[str, Field(pattern=r"^https://")]

    @field_validator("stages")
    @classmethod
    def no_repeats(cls, v):
        seen = [i for st in v for i in st.items]
        dup = sorted({i for i in seen if seen.count(i) > 1})
        if dup: raise ValueError(f"build lists the same item more than once: {', '.join(dup)}")
        return v

    @field_validator("ratio")
    @classmethod
    def sums_to_100(cls, v):
        if sum(v) != 100: raise ValueError(f"build mix must sum to 100, got {sum(v)}")
        return v

class Item(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    id: Slug
    name: Text
    color: Literal["Orange", "Green", "Purple"]
    tier: Annotated[int, Field(ge=1, le=5)]
    tags: Text
    effect: Text
    url: Annotated[str, Field(pattern=r"^https://")]
    limited: bool = False
    components: list[Slug] | None = None
    stats: list[list[str]] | None = None
    statsVerifiedOn: Annotated[str, Field(pattern=r"^\d{4}-\d{2}-\d{2}$")] | None = None

def validate(heroes: list, items: list) -> None:
    errors = []
    for kind, model, rows in (("hero", Hero, heroes), ("item", Item, items)):
        seen, names = set(), set()
        for n, row in enumerate(rows):
            if not isinstance(row, dict): errors.append(f"{kind} #{n}: not an object"); continue
            try:
                rec = model.model_validate(row)
                if rec.id in seen: errors.append(f"{kind} {rec.id}: duplicate id")
                if rec.name in names: errors.append(f"{kind} {rec.id}: duplicate name '{rec.name}' (threat answers are looked up by name)")
                seen.add(rec.id); names.add(rec.name)
            except Exception as e:
                errors.append(f"{kind} #{n} ({row.get('id', '?')}): " + str(e).replace("\n", " | ")[:300])
    item_ids = {i.get("id") for i in items if isinstance(i, dict)}
    for h in (h for h in heroes if isinstance(h, dict)):
        for st in h.get("stages", []):
            for iid in st.get("items", []):
                if iid not in item_ids: errors.append(f"hero {h.get('id')}: build stage '{st.get('label')}' names unknown item '{iid}'")
    if errors:
        raise SystemExit("game data failed validation:\n  " + "\n  ".join(errors[:40]) + (f"\n  … {len(errors) - 40} more" if len(errors) > 40 else ""))
