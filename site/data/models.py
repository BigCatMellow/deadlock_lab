"""Input contracts for the companion's game data, checked before anything is written to the database.
A change to the source data that breaks one of these stops the build with the record and field named."""
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator

Slug = Annotated[str, Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")]
Text = Annotated[str, Field(min_length=2)]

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
    model_config = ConfigDict(extra="allow")  # the companion keeps extra display fields the lab doesn't use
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
    url: HttpUrl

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
    model_config = ConfigDict(extra="allow")
    id: Slug
    name: Text
    color: Literal["Orange", "Green", "Purple"]
    tier: Annotated[int, Field(ge=1, le=5)]
    tags: Text
    effect: Text
    url: HttpUrl
    limited: bool = False

def validate(heroes: list, items: list) -> None:
    errors = []
    for kind, model, rows in (("hero", Hero, heroes), ("item", Item, items)):
        seen = set()
        for n, row in enumerate(rows):
            try:
                rec = model.model_validate(row)
                if rec.id in seen: errors.append(f"{kind} {rec.id}: duplicate id")
                seen.add(rec.id)
            except Exception as e:
                errors.append(f"{kind} #{n} ({row.get('id', '?')}): " + str(e).replace("\n", " | ")[:300])
    item_ids = {i.get("id") for i in items}
    for h in heroes:
        for st in h.get("stages", []):
            for iid in st.get("items", []):
                if iid not in item_ids: errors.append(f"hero {h.get('id')}: build stage '{st.get('label')}' names unknown item '{iid}'")
    if errors:
        raise SystemExit("game data failed validation:\n  " + "\n  ".join(errors[:40]) + (f"\n  … {len(errors) - 40} more" if len(errors) > 40 else ""))
