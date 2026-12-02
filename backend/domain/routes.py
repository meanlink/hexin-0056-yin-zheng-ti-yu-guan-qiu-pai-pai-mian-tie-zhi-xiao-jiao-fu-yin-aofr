from fastapi import APIRouter, Depends

from core.access import allow
from core.db import transaction
from domain import history, issue, ledger, models, press_receipt, reprints
from domain.contracts import Code, FaceCheck, Historical, PrintEntry, RecutEntry, Supply

router=APIRouter()


@router.get("/face-patterns/{code}")
def face(code:Code,_=Depends(allow())):
    with transaction() as conn:
        return models.pattern(conn,code)


@router.get("/transfer-rolls/{code}")
def roll(code:Code,_=Depends(allow())):
    with transaction() as conn:
        return models.roll(conn,code)


@router.post("/alignment-history",status_code=201)
def add_history(body:Historical,_=Depends(allow("admin"))):
    with transaction() as conn:
        return history.record(conn,body)


@router.post("/reprints",status_code=202)
def new(body:PrintEntry,user=Depends(allow("operator","admin"))):
    with transaction() as conn:
        return reprints.new(conn,body,user["id"])


@router.get("/reprints/{key}")
def print_log(key:int,_=Depends(allow())):
    with transaction() as conn:
        return ledger.print_record(conn,key)


@router.post("/reprints/{key}/recut",status_code=202)
def recut(key:int,body:RecutEntry,user=Depends(allow("operator","admin"))):
    with transaction() as conn:
        return reprints.recut(conn,key,body,user["id"])


@router.post("/reprints/{key}/cut-strip",status_code=201)
def cut(key:int,body:Supply,user=Depends(allow("operator","admin"))):
    with transaction() as conn:
        return issue.cut(conn,key,body.roll_code,user["id"])


@router.post("/transfer-strips/{key}/measure")
def mark(key:int,body:FaceCheck,user=Depends(allow("admin"))):
    with transaction() as conn:
        return press_receipt.check(conn,key,body,user["id"])
