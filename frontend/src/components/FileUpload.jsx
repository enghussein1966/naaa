import React, { useRef } from 'react';
import './FileUpload.css';

const FileUpload = ({ onFileUpload, accept = '*', multiple = false }) => {
  const fileInputRef = useRef(null);

  const handleFileChange = (e) => {
    const files = e.target.files;
    if (files && files.length > 0) {
      if (multiple) {
        onFileUpload(Array.from(files));
      } else {
        onFileUpload(files[0]);
      }
    }
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    e.stopPropagation();
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    const files = e.dataTransfer.files;
    if (files && files.length > 0) {
      if (multiple) {
        onFileUpload(Array.from(files));
      } else {
        onFileUpload(files[0]);
      }
    }
  };

  return (
    <div
      className="file-upload-container"
      onDragOver={handleDragOver}
      onDrop={handleDrop}
      onClick={() => fileInputRef.current?.click()}
    >
      <input
        type="file"
        ref={fileInputRef}
        onChange={handleFileChange}
        accept={accept}
        multiple={multiple}
        style={{ display: 'none' }}
      />
      <div className="upload-icon">📁</div>
      <p>اسحب الملف هنا أو انقر للاختيار</p>
      <span className="upload-hint">الصيغ المدعومة: {accept}</span>
    </div>
  );
};

export default FileUpload;
