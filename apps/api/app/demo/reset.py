from app.db.session import SessionLocal, init_db
from app.demo.service import reset_demo


def main() -> int:
    init_db()
    with SessionLocal() as session:
        result = reset_demo(session)
    print(result.model_dump_json(indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
