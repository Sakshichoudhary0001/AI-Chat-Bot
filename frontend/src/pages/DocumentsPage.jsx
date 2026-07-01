import { useEffect, useState } from 'react';
import api from '../api/client';

const DocumentsPage = () => {
  const [documents, setDocuments] = useState([]);
  const [file, setFile] = useState(null);

  const loadDocuments = async () => {
    const { data } = await api.get('/documents');
    setDocuments(data);
  };

  useEffect(() => {
    loadDocuments();
  }, []);

  const handleUpload = async (event) => {
    event.preventDefault();
    if (!file) return;
    const formData = new FormData();
    formData.append('file', file);
    await api.post('/documents/upload', formData, { headers: { 'Content-Type': 'multipart/form-data' } });
    await loadDocuments();
  };

  return (
    <div className="container">
      <div className="card" style={{ padding: '1rem' }}>
        <h2>Knowledge base</h2>
        <p className="small-muted">Upload PDF, DOCX, or TXT files to enrich the chatbot with RAG-powered context.</p>
        <form className="form-grid" onSubmit={handleUpload}>
          <input type="file" onChange={(event) => setFile(event.target.files[0])} />
          <button className="button" type="submit">Upload document</button>
        </form>
        <div className="grid" style={{ marginTop: '1rem' }}>
          {documents.map((document) => (
            <div key={document.id} className="card" style={{ padding: '1rem' }}>
              <strong>{document.filename}</strong>
              <div className="small-muted">{document.file_type}</div>
              <div style={{ marginTop: '0.5rem' }}>{document.content_text?.slice(0, 160)}...</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default DocumentsPage;
