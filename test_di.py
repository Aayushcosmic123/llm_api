
from fastapi import FastAPI, Depends

app = FastAPI()


class GreetingService:

    def greet(self, name: str):

        return f"Hello, {name}"


def get_service() -> GreetingService:

    print("Creating GreetingService")

    return GreetingService()


@app.get("/greet")
def greet(

    name: str,

    service: GreetingService = Depends(get_service)

):

    print("Executing endpoint")

    return {
        "message": service.greet(name)
    }
