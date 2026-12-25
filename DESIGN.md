## CONSUMER DESIGN
Generally, the consumer reads the data from RabbitMQ queue in which, the embedding from the "natureOfBusiness" will be generated and stored into DB

There are few consideration that are taken:
1. The lines are validated such that some fields are mandatory e.g. "registrationNumber" and "updatedAt". Null lines or lines without either of these are discarded immediately
2. Optional fields (the rest) will have default value set if not exists
3. The data are upserted into database based on "registrationNumber" and "updatedAt". Only the entry with the latest "updatedAt" is updated. This is to ensure that the data is not stale in case of duplicate rows
4. Embeddings are generated for "natureOfBusiness" and "companyName" because the only these 2 dont have 'standardized' form.
5. The "industry" and "state" value are stored as is as they have a standardized set of values
6. The FastEmbed package is used with AAI/bge-small-en-v1.5 model to generate the embeddings



## SERVICE DESIGN
The service takes the a reference registrationNumber and find for similar companies. To do this, a query with multi-order is made which combine traditional field value ordering, and the cosine vectore similarities.

The order is as below:
 1. Industry. Company in a the same industry is prioritized.
 2. Nature of Business. The nature of business embedding for this is calculated using pgvector operator
 3. Company Name. The company name embedding for this is calculated using pgvector operator. This is ranked lower because the name might not describe the business well but it might helps in some way
 4. State. While its not particularly important to include state. But it is intuitive and natural for one to find business that located nearby.


## UI DESIGN
A simple server is set using FastAPI to show the recommendation in action


## AREA OF IMPROVEMENT
1. Possibly more message validation can be implemented by inspecting message metadata such as the AMQP message_id to detect for duplcation, instead of relying on 'updateAt' which sometimes missing.
2. Usage of embedding model that supports Malay and English might result in more accurate recommendation.
3. The reading could be optimized further e.g. implement sql update in batch instead of calling upsert for every lines, reducing transport overhead
4. I am not sure if the registration numbers holds some semantic in the formatting, (e.g. number in certain position might indicate the industry, or location) it would be easier and possibly more performance to do the processing on that instead of processing texts.
 





        
        