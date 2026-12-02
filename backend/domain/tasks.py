from core.errors import DomainError
from domain.plans import predict


def run(conn,kind,payload):
    if kind!="face-transfer":
        raise DomainError(400,"Unsupported transfer task")
    return predict(conn,payload["reprint_id"])
