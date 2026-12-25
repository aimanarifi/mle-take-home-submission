"""
This module

read the data from message quese,
run text embedding,
and update the database
"""

from email.mime import message
import os
import asyncio
import json
from typing import Final

import aio_pika
from aio_pika.abc import AbstractIncomingMessage
from fastembed import TextEmbedding
import psycopg




QUEUE: Final = "company-events"

class EmbeddingGenerator:
    """singleton embedding generator class"""

    _embedding_model: TextEmbedding = None

    def __new__(cls, *args, **kwargs):
        if cls._embedding_model is None:
            cls._embedding_model = super().__new__(cls)

            cls._embedding_model = TextEmbedding()
        return cls._embedding_model
    
    def generate_text_embedding(self, text: str) -> list[float]:
        """Generate a text embedding for the given text."""
        return self._embedding_model.embed(text)

class DBClient:
    """singleton database client class"""

    _db_client: DBClient = None
    _conn = None


    def __new__(cls, *args, **kwargs):
        if cls._db_client is None:
            cls._db_client = super().__new__(cls)

            #initialize the database client here
            #cls._db_client = ...
        return cls._db_client

    def connect(self):
        """Connect to the database."""
        if self._conn is None: 
            conn = psycopg.connect(
            host=os.environ.get("DB_HOST", "localhost"),
            dbname =os.environ.get("DB_NAME", "companies"),
            user=os.environ.get("DB_USER", "postgres"), 
            password=os.environ.get("DB_PASSWORD", "postgres")
            )

            self._conn = conn

        return conn
    
        pass

    def disconnect(self):
        """Disconnect from the database."""
        if self._conn is not None and self._conn.closed == 0:
            self._conn.close()
            self._conn = None

    


def upsert_company_data(data : any) -> None:
    """Upsert the company data into the database."""

    db_client = DBClient()
    conn = db_client.connect()

    #only upsert new or latest data
    conn.execute("""
                INSERT INTO public.companies_info (
                    reg_no,
                    name,
                    business_nature,
                    industry,
                    location_state,
                    business_nature_embedding,
                    name_embedding,
                    last_updated
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (reg_no)
                DO UPDATE SET
                    name = EXCLUDED.name,
                    business_nature = EXCLUDED.business_nature,
                    industry = EXCLUDED.industry,
                    location_state = EXCLUDED.location_state,
                    business_nature_embedding = EXCLUDED.business_nature_embedding,
                    name_embedding = EXCLUDED.name_embedding,
                    last_updated = EXCLUDED.last_updated
                WHERE public.companies_info.last_updated < EXCLUDED.last_updated
                """
             , (data["registrationNumber"],
                data["data"]["companyName"], 
                data["data"]["natureOfBusiness"], 
                data["data"]["industry"], 
                data["data"]["state"], 
                data["NOB_embedding"][0].tolist(),
                data["CN_embedding"][0].tolist(),
                data["updatedAt"], 
                )
            )
    comm = conn.commit()


async def process_company_data(message: AbstractIncomingMessage, isTest: bool = False) -> None:

    msg_bytes = None
    if not isTest:

        if not message or not message.body:
            print(f"Skipping empty data")
            return
        
        msg_bytes = message.body

    else:
        #sample input
        msg_bytes = b'{"type": "company-upserted", "registrationNumber": "SYN-001777", "updatedAt": "2026-08-14T08:00:00+08:00", "data": {"companyName": "Global Maju Packaging Sdn. Bhd.", "natureOfBusiness": "Production of rubber gloves for export", "state": "Negeri Sembilan", "industry": "Manufacturing"}}'
    
    print(f"Received message: {msg_bytes}")
 
    data = None

    #decode message body

    try:
        data = json.loads(msg_bytes.decode())
    except json.JSONDecodeError:
        print(f"Skipping invalid data")
        return

    #data validation and sanitization
    if "registrationNumber" not in data:
        print(f"Skipping data with missing registrationNumber")
        return

    regNum = data["registrationNumber"]
    if regNum is None or not regNum.startswith("SYN-"):
        print(f"Skipping data with invalid registrationNumber")
        return

    #generate embedding
    embedding_model = EmbeddingGenerator();

    NOB_embedding = list(embedding_model.embed(data["data"]["natureOfBusiness"] if "natureOfBusiness" in data["data"] else ""))
    CN_embedding = list(embedding_model.embed(data["data"]["companyName"] if "companyName" in data["data"] else ""))

    data["NOB_embedding"] = NOB_embedding
    data["CN_embedding"] = CN_embedding

    upsert_company_data(data)

    return



async def read_from_queue_and_process_embedding(url:str) -> None:

    connection = await aio_pika.connect_robust(url)

    channel = await connection.channel()

    queue = await channel.declare_queue(QUEUE, durable=True)

    await queue.consume(process_company_data, no_ack=True)
    await asyncio.Future()






def main() -> None:

    #port = os.environ.get("RABBITMQ_PORT", "5672")   
    #rabbitmq_url = os.environ.get("RABBITMQ_URL", f"amqp://guest:guest@localhost:{port}/")
    #count = asyncio.run(read_from_queue_and_process_embedding(rabbitmq_url))
    #print(f"processed {count} company data")

    # b'{"type": "company-upserted", "registrationNumber": "SYN-001777", "updatedAt": "2026-08-14T09:00:00+08:00", "data": {"companyName": "Global Maju Packaging Sdn. Bhd.", "natureOfBusiness": "Production of rubber gloves for export", "state": "Negeri Sembilan", "industry": "Manufacturing"}}'
    asyncio.run(process_company_data(None, isTest=True))

if __name__ == "__main__":
    main()