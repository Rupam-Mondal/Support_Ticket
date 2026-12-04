from langchain_text_splitters import RecursiveCharacterTextSplitter , MarkdownHeaderTextSplitter

CHUNK_SIZE=400
CHUNK_OVERLAP=60
def chunking(documents):
    text = documents[0].page_content
    header_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=[
            ("##" , "section"),
            ("###" , "runbook")
        ]
    )
    sections = header_splitter.split_text(text)
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )
    return splitter.split_documents(documents)
