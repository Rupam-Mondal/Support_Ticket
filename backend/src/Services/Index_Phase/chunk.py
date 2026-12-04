from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

CHUNK_SIZE=400
CHUNK_OVERLAP=60
def chunking(documents):
    """Split the knowledge base without losing its section/runbook context."""
    text = "\n\n".join(document.page_content for document in documents)
    header_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=[
            ("#", "document_title"),
            ("##", "section"),
            ("###", "runbook"),
        ],
        strip_headers=False,
    )
    sections = header_splitter.split_text(text)
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )
    chunks = splitter.split_documents(sections)

    for index, chunk in enumerate(chunks, start=1):
        chunk.metadata.update({
            "source": documents[0].metadata.get("source", "knowledge_base"),
            "chunk_number": index,
        })

    return chunks
