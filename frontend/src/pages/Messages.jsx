import React, { useState } from 'react';
import { sendMessage } from '../services/api';

const Messages = () => {
  const [message, setMessage] = useState({
    recipient: '',
    subject: '',
    body: '',
    type: 'email'
  });
  const [sending, setSending] = useState(false);

  const handleSend = async (e) => {
    e.preventDefault();
    setSending(true);
    try {
      await sendMessage(message);
      alert('تم إرسال الرسالة بنجاح');
      setMessage({ recipient: '', subject: '', body: '', type: 'email' });
    } catch (err) {
      alert('فشل إرسال الرسالة');
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="messages-page">
      <h1>إرسال رسالة</h1>
      
      <form onSubmit={handleSend} className="message-form">
        <div className="form-group">
          <label>نوع الرسالة</label>
          <select value={message.type} onChange={(e) => setMessage({...message, type: e.target.value})}>
            <option value="email">بريد إلكتروني</option>
            <option value="sms">SMS</option>
            <option value="notification">إشعار داخلي</option>
          </select>
        </div>

        <div className="form-group">
          <label>المستلم</label>
          <input
            type="text"
            value={message.recipient}
            onChange={(e) => setMessage({...message, recipient: e.target.value})}
            placeholder={message.type === 'sms' ? 'رقم الهاتف' : 'البريد الإلكتروني'}
            required
          />
        </div>

        {message.type !== 'sms' && (
          <div className="form-group">
            <label>الموضوع</label>
            <input
              type="text"
              value={message.subject}
              onChange={(e) => setMessage({...message, subject: e.target.value})}
              required
            />
          </div>
        )}

        <div className="form-group">
          <label>الرسالة</label>
          <textarea
            value={message.body}
            onChange={(e) => setMessage({...message, body: e.target.value})}
            rows="6"
            required
          />
        </div>

        <button type="submit" disabled={sending} className="btn-primary">
          {sending ? 'جاري الإرسال...' : 'إرسال'}
        </button>
      </form>
    </div>
  );
};

export default Messages;
