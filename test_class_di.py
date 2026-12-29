
from typing import Annotated

from fastapi import FastAPI, Depends, Query

app = FastAPI()


class Pagination:

    def __init__(

        self,

        skip: Annotated[int, Query(ge=0)] = 0,

        limit: Annotated[
            int,
            Query(ge=1, le=100)
        ] = 10

    ):

        print("Creating Pagination")

        self.skip = skip
        self.limit = limit


PaginationDep = Annotated[
    Pagination,
    Depends()
]


class Multiplier:

    def __init__(self, factor: int):

        print("Initializing multiplier:", factor)

        self.factor = factor

    def __call__(self, value: int):

        print("Executing multiplier:", self.factor)

        return value * self.factor


multiply_by_10 = Multiplier(10)

multiply_by_20 = Multiplier(20)


@app.get("/documents")
def documents(
    pagination: PaginationDep
):

    return {
        "skip": pagination.skip,
        "limit": pagination.limit
    }


@app.get("/multiply10")
def multiply10(
    result: Annotated[
        int,
        Depends(multiply_by_10)
    ]
):

    return {"result": result}


@app.get("/multiply20")
def multiply20(
    result: Annotated[
        int,
        Depends(multiply_by_20)
    ]
):

    return {"result": result}


@app.get("/cache")
def cache(

    a: Annotated[int, Depends(multiply_by_10)],

    b: Annotated[int, Depends(multiply_by_10)],

    c: Annotated[int, Depends(multiply_by_20)]

):

    return {
        "a": a,
        "b": b,
        "c": c
    }
