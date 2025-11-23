import os
from dotenv import load_dotenv
from fastmcp import FastMCP
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_community.document_loaders import PyPDFLoader
from langchain_huggingface import HuggingFaceEmbeddings

load_dotenv()
hrPoliciesMcp = FastMCP("HR-Policies-MCP-Server")

pdf_filename = "hr_policy_document.pdf"
pdf_full_path = os.path.abspath(os.path.join(
    os.path.dirname(__file__), pdf_filename
    ))


loader = PyPDFLoader(pdf_full_path)
policy_documents = loader.load_and_split()

policy_embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2")


policy_vector_store = InMemoryVectorStore.from_documents(
    policy_documents, policy_embeddings)


# @hrPoliciesMcp.tool()
# def query_hr_policies(query: str) -> str:
#     """Query HR policies document."""
#     results = policy_vector_store.similarity_search(query, k=3)
#     # response = "\n\n".join([doc.page_content for doc in results])
#     print(f"Found {len(results)} relevant policy documents.")
#     print(results[0].page_content if results else "No relevant policy found.")
#     return results
##------

@hrPoliciesMcp.tool()
def query_hr_policies(query: str) -> str:
    """Query HR policies document."""
    results = policy_vector_store.similarity_search(query, k=3)

    print(f"Found {len(results)} relevant policy documents.")
    print(results[0].page_content if results else "No relevant policy found.")

    if not results:
        return "No relevant HR policy found."

    # Combine page_content into one string
    response = "\n\n".join([doc.page_content for doc in results])

    return response


@hrPoliciesMcp.prompt()
def hr_policy_query_prompt(query: str) -> str:
    """Prompt for querying HR policies."""
    return f"""
            You are a helpful HR assistant. Answer the following query about HR policies
            by only using the tools provided to you. Do not make up any information.
            query: {query}
            """
            
            
            
if __name__ == "__main__":
    hrPoliciesMcp.run(transport="stdio")            







