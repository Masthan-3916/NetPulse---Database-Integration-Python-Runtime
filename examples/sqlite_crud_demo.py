from pathlib import Path
from tempfile import TemporaryDirectory

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.db.database import Base
from app.db.models import DeviceRow


def main() -> None:
    with TemporaryDirectory() as directory:
        database_path = Path(directory) / "crud_demo.db"
        engine = create_engine(f"sqlite:///{database_path}")
        Base.metadata.create_all(bind=engine)

        with Session(engine) as session:
            session.add(
                DeviceRow(
                    device_id="DEMO-1",
                    name="Demo router",
                    device_type="router",
                    ip_address="192.0.2.1",
                    status="online",
                )
            )
            session.commit()
            print("Create: added DEMO-1")

            device = session.scalar(
                select(DeviceRow).where(DeviceRow.device_id == "DEMO-1")
            )
            print(f"Read: found {device.name}")

            device.status = "offline"
            session.commit()
            print(f"Update: status is now {device.status}")

            session.delete(device)
            session.commit()
            print("Delete: removed DEMO-1 from the temporary database")

        engine.dispose()


if __name__ == "__main__":
    main()