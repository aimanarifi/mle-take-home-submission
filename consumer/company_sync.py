"""
This module

read the data from message quese,
run text embedding,
and update the database
"""

import asyncio
import json
import aio_pika
import os
from typing import Final

from aio_pika.abc import AbstractIncomingMessage

QUEUE: Final = "company-events"


def embed_text(text: str) -> list[float]:
    """Generate a text embedding for the given text."""
    # Placeholder for actual embedding logic
    return [0.0] * 768  # Example: return a dummy embedding vector of size 768

def upsert_company_data(data : any) -> None:
    """Upsert the company data into the database."""
    # Placeholder for actual database upsert logic
    pass

async def process_company_data(message: AbstractIncomingMessage):

    print(f"Received message: {message.body}")

    if not message or not message.body:
        print(f"Skipping empty data")
        return

    data = None

    #decode message body
    
    try:
        data = json.loads(message.body.decode())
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
    NOB_embedding = embed_text(data["data"]["natureOfBusiness"])
    CN_embedding = embed_text(data["data"]["companyName"])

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

    port = os.environ.get("RABBITMQ_PORT", "5672")   
    rabbitmq_url = os.environ.get("RABBITMQ_URL", f"amqp://guest:guest@localhost:{port}/")
    count = asyncio.run(read_from_queue_and_process_embedding(rabbitmq_url))
    print(f"processed {count} company data")


if __name__ == "__main__":
    main()