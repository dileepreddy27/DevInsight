from service import greeting

def handler(name: str) -> str:
    return greeting(name)
