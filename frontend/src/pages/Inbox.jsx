import React, { useState, useEffect } from 'react';
import { getInbox } from '../services/api';
import LoadingSpinner from '../components/LoadingSpinner';

const Inbox = () => {
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedMessage, setSelectedMessage] = useState(null);

  useEffect(() => {
    loadMessages();
  }, []);

  const loadMessages = async () => {
    try {
      const data = await getInbox();
      setMessages(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <LoadingSpinner />;

  return (
    <div className="inbox-page">
      <h1>صندوق الوارد</h1>
      
      <div className="inbox-container">
        <div className="messages-list">
          {messages.map(msg => (
            <div
              key={msg.id}
              className={`message-item ${!msg.is_read ? 'unread' : ''} ${selectedMessage?.id === msg.id ? 'selected' : ''}`}
              onClick={() => setSelectedMessage(msg)}
            >
              <div className="message-header">
                <span className="sender">{msg.sender}</span>
                <span className="date">{new Date(msg.created_at).toLocaleDateString('ar')}</span>
              </div>
              <div className="message-subject">{msg.subject}</div>
              <div className="message-preview">{msg.body.substring(0, 50)}...</div>
            </div>
          ))}
        </div>

        {selectedMessage && (
          <div className="message-detail">
            <h2>{selectedMessage.subject}</h2>
            <div className="message-meta">
              <span><strong>من:</strong> {selectedMessage.sender}</span>
              <span><strong>التاريخ:</strong> {new Date(selectedMessage.created_at).toLocaleString('ar')}</span>
            </div>
            <div className="message-body">
              {selectedMessage.body}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default Inbox;
