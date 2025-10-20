// src/components/ConversationDetail.jsx

import React, { useState, useEffect, useRef } from 'react';
import apiClient from '../api';
import { useAuth } from '../AuthContext';

const ConversationDetail = ({ conversationId }) => {
    const [conversation, setConversation] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const [newMessage, setNewMessage] = useState('');
    const { user } = useAuth();
    const messagesEndRef = useRef(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    useEffect(() => {
        const fetchConversation = async () => {
            if (!conversationId) return;
            try {
                setLoading(true);
                setError('');
                const response = await apiClient.get(`/quran/messages/${conversationId}/`);
                setConversation(response.data);
            } catch (err) {
                setError('خطا در بارگذاری پیام‌ها.');
                console.error('Fetch conversation detail error:', err);
            } finally {
                setLoading(false);
            }
        };

        fetchConversation();
    }, [conversationId]);

    useEffect(() => {
        scrollToBottom();
    }, [conversation?.messages]);


    const handleSendMessage = async (e) => {
        e.preventDefault();
        if (!newMessage.trim() || !conversation) return;

        const otherParticipant = conversation.participants.find(p => p.id !== user.id);
        if (!otherParticipant) return;

        try {
            const response = await apiClient.post('/quran/messages/send/', {
                recipient_id: otherParticipant.id,
                text: newMessage,
            });
            setConversation(prev => ({
                ...prev,
                messages: [...prev.messages, response.data]
            }));
            setNewMessage('');
        } catch (err) {
            console.error('Send message error:', err);
            setError('خطا در ارسال پیام.');
        }
    };

    if (!conversationId) {
        return (
            <div className="conversation-detail-pane placeholder">
                <i className="bi bi-chat-dots"></i>
                <p>برای مشاهده پیام‌ها، یک گفتگو را از لیست انتخاب کنید.</p>
            </div>
        );
    }

    if (loading) {
        return <div className="conversation-detail-pane"><div className="loading-spinner"></div></div>;
    }

    if (error) {
        return <div className="conversation-detail-pane"><div className="error-message">{error}</div></div>;
    }

    return (
        <div className="conversation-detail-pane">
            <div className="messages-area">
                {conversation && conversation.messages.map(msg => (
                    <div key={msg.id} className={`message-bubble ${msg.sender.id === user.id ? 'sent' : 'received'}`}>
                        <p>{msg.text}</p>
                        <span className="message-time">{new Date(msg.sent_at).toLocaleTimeString('fa-IR', { hour: '2-digit', minute: '2-digit' })}</span>
                    </div>
                ))}
                <div ref={messagesEndRef} />
            </div>
            <form className="message-input-form" onSubmit={handleSendMessage}>
                <input
                    type="text"
                    value={newMessage}
                    onChange={(e) => setNewMessage(e.target.value)}
                    placeholder="پیام خود را بنویسید..."
                />
                <button type="submit"><i className="bi bi-send-fill"></i></button>
            </form>
        </div>
    );
};

export default ConversationDetail;