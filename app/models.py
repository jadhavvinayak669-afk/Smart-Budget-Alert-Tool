import unicodedata
from datetime import date
from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field, field_validator

Money = Annotated[int, Field(ge=1, le=100000000)]
Identifier = Annotated[int, Field(ge=1, le=9007199254740991)]


class Body(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    @field_validator("note", "name", mode="before", check_fields=False)
    @classmethod
    def clean(cls, value):
        if isinstance(value, str):
            if any(unicodedata.category(c) in ("Cc","Cs") for c in value):
                raise ValueError("Remove control characters.")
            return value.strip()
        return value


class Budget(Body):
    name: str = Field(min_length=1, max_length=40)
    limit_paise: Money
    threshold_pct: int = Field(ge=1, le=100)

    @field_validator("name", mode="before")
    @classmethod
    def collapse(cls, value):
        if isinstance(value, str) and not any(unicodedata.category(c)=="Cc" for c in value):
            return " ".join(value.split())
        return value

    def values(self) -> tuple:
        return self.name, unicodedata.normalize("NFKC",self.name).casefold(), self.limit_paise, self.threshold_pct


class Create(Budget):
    month: str = Field(pattern=r"^[0-9]{4}-(0[1-9]|1[0-2])$")
    threshold_pct: int = Field(default=80, ge=1, le=100)


class Entry(Body):
    budget_id: Identifier
    amount_paise: Money
    expense_date: str = Field(pattern=r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
    note: str = Field(default="", max_length=160)

    @field_validator("expense_date")
    @classmethod
    def calendar(cls, value: str) -> str:
        date.fromisoformat(value)
        return value

    def values(self) -> tuple:
        return self.budget_id, self.amount_paise, self.expense_date, self.note
