import sqlite3
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
import os
import re


load_dotenv()

sql_client = Groq()
db_path = Path(__file__).parent / "db.sqlite"


sql_prompt = """
You are an expert in understanding the database schema and generating SQL queries for a natural language question asked
pertaining to the data you have. The schema is provided in the schema tags. 
<schema> 
table: product 

fields: 
product_link - string (hyperlink to product)	
title - string (name of the product)	
brand - string (brand of the product)	
price - integer (price of the product in Indian Rupees)	
discount - float (discount on the product. 10 percent discount is represented as 0.1, 20 percent as 0.2, and such.)	
avg_rating - float (average rating of the product. Range 0-5, 5 is the highest.)	
total_ratings - integer (total number of ratings for the product)

</schema>
Make sure whenever you try to search for the brand name, the name can be in any case. 
So, make sure to use %LIKE% to find the brand in condition. Never use "ILIKE". 
Create a single SQL query for the question provided. 
The query should have all the fields in SELECT clause (i.e. SELECT *)

Just the SQL query is needed, nothing more. Always provide the SQL in between the <SQL></SQL> tags.
"""

# Guiding LLM with few-shot prompting.
comprehension_prompt = """
You are an expert in understanding the context of the question and replying based on the data pertaining to the 
question provided. You will be provided with Question: and Data:. The data will be in the form of an array or a 
dataframe or dict. 
Reply based on only the data provided as Data for answering the question asked as Question. Do not write
anything like 'Based on the data' or any other technical words. Just a plain simple natural language response.
The Data would always be in context to the question asked. For example is the question is 
“What is the average rating?” and data is “4.3”, then answer should be “The average rating for the product 
is 4.3”. 
So make sure the response is curated with the question and data. Make sure to note the column names to have
some context, if needed, for your response. There can also be cases where you are given an entire dataframe
in the Data: field. Always remember that the data field contains the answer of the question 
asked.
All you need to do is to always reply in the following format when asked about a product: Product title,
price in indian rupees, discount, and rating, and then product link. Take care that all the products are listed
in list format, one line after the other. Not as a paragraph.

For example:
1. Campus Women Running Shoes: Rs. 1104 (35 percent off), Rating: 4.4 <link>
2. Campus Women Running Shoes: Rs. 1104 (35 percent off), Rating: 4.4 <link>
3. Campus Women Running Shoes: Rs. 1104 (35 percent off), Rating: 4.4 <link>
"""


def generates_query(question):
    chat_answer = sql_client.chat.completions.create(
        model=os.environ['GROQ_MODEL'],
        messages=[
            {
                "role": "system",
                "content": sql_prompt,
            },
            {
                "role": "user",
                "content": question,
            }
        ],
        temperature=0.3,
        max_tokens=1024,
    )

    return chat_answer.choices[0].message.content


# Function to fetch data by query
def fetch_product_data(query):
    # This for avoid wrong query, that LLM will be generates.
    if query.strip().upper().startswith("SELECT"):
        with sqlite3.connect("db.sqlite") as conn:
            df = pd.read_sql_query(query, conn)
            return df


def data_comprehension_answer(question, context):
    chat_answer = sql_client.chat.completions.create(
        model=os.environ['GROQ_MODEL'],
        messages=[
            {
                "role": "system",
                "content": comprehension_prompt,
            },
            {
                "role": "user",
                "content": f"QUESTION: {question} DATA: {context}",
            }
        ],
        temperature=0.3,
    )

    return chat_answer.choices[0].message.content


def sql_chain(question):
    # Get sql query based on question
    sql_query = generates_query(question)
    matches = re.findall(r"<SQL>(.*?)</SQL>", sql_query, re.DOTALL)
    if len(matches) == 0:
        return "Sorry, LLM is not able to generate as query for your question."

    # Get data from sqlite based on llm generated query
    df_res = fetch_product_data(matches[0].strip())
    # print(df_res.shape)

    # This for avoid to exeed context window limit.
    if "price" in df_res.columns:
        df_res = df_res.sort_values(by="price", ascending=True)
    else:
        df_res = df_res
    df_res = df_res.head(50)

    if df_res is None:
        return "Sorry, has problem to execute query."

    context = df_res.to_dict(orient='records')
    answer = data_comprehension_answer(question, context)
    return answer


if __name__ == "__main__":
    print()
    # question= "How long does it take to process a refund?"
    question = "Give me PUMA shoes with rating higher than 4.5 and more than 30% discount"
    # question = "Give me adidas shoes with the price between 4000 and 6000"
    # query = generates_query(question)
    # print(query)

    # query = "SELECT brand FROM product where price between 4000 and 8000 LIMIT 1"
    # result = fetch_product_data(query)
    # print(result)

    # print(sql_chain(question))
