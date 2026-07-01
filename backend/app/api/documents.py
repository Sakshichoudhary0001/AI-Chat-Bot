import json
from io import BytesIO
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.models.document import Document
from app.models.embedding import Embedding
from app.models.user import User
from app.schemas.document import DocumentOut
from app.services.rag_service import RAGService

router = APIRouter(prefix="/documents", tags=["documents"])
rag_service = RAGService()


@router.post("/upload", response_model=DocumentOut)
async def upload_document(
    file: Annotated[UploadFile, File(...)],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DocumentOut:
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is required")

    content_bytes = await file.read()
    file_type = file.filename.split(".")[-1].lower()

    if file_type == "txt":
        content_text = content_bytes.decode("utf-8", errors="ignore")
    elif file_type == "pdf":
        try:
            from pypdf import PdfReader

            reader = PdfReader(BytesIO(content_bytes))
            content_text = "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as exc:
            raise HTTPException(status_code=400, detail="Unable to parse PDF") from exc
    elif file_type == "docx":
        try:
            import docx

            document = docx.Document(BytesIO(content_bytes))
            content_text = "\n".join(paragraph.text for paragraph in document.paragraphs if paragraph.text)
        except Exception as exc:
            raise HTTPException(status_code=400, detail="Unable to parse DOCX") from exc
    else:
        raise HTTPException(status_code=400, detail="Unsupported file format")

    document = Document(user_id=current_user.id, filename=file.filename, file_type=file_type, content_text=content_text)
    db.add(document)
    db.commit()
    db.refresh(document)

    chunks = rag_service.chunk_text(content_text)
    for chunk in chunks:
        embedding_vector = rag_service.create_embedding_vector(chunk)
        db.add(Embedding(document_id=document.id, chunk_text=chunk, embedding_vector=json.dumps(embedding_vector)))

    db.commit()
    return DocumentOut(id=document.id, filename=document.filename, file_type=document.file_type, content_text=document.content_text)


@router.get("", response_model=list[DocumentOut])
def list_documents(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> list[DocumentOut]:
    documents = db.query(Document).filter(Document.user_id == current_user.id).all()
    return [DocumentOut(id=item.id, filename=item.filename, file_type=item.file_type, content_text=item.content_text) for item in documents]
