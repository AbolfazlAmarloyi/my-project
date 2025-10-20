// src/components/ConversationList.jsx

import React, { useState, useEffect } from 'react';
import apiClient from '../api';
import { useAuth } from '../AuthContext';
import NewConversationModal from './NewConversationModal';

const ConversationList = ({ selectedConversationId, onSelectConversation }) => {
    const [conversations, setConversations] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [isModalOpen, setIsModalOpen] = useState(false);
    const { user } = useAuth();

    useEffect(() => {
        const fetchConversations = async () => {
            if (!user) {
                setLoading(false);
                return;
            }
            try {
                setLoading(true);
                // --- این آدرس صحیح و نهایی است که باید فراخوانی شود ---
                const response = await apiClient.get('/quran/messages/');
                setConversations(response.data.results);
                setError(null);
            } catch (err) {
                setError('خطا در دریافت لیست گفتگوها.');
                console.error('Error fetching conversations:', err);
            } finally {
                setLoading(false);
            }
        };

        fetchConversations();
    }, [user]);

    const getOtherParticipant = (participants) => {
        return participants?.find(p => p.id !== user.id);
    };

    if (loading) {
        return <div className="conversation-list-pane"><div className="loading-spinner"></div></div>;
    }

    if (error) {
        return <div className="conversation-list-pane"><div className="error-message">{error}</div></div>;
    }

    if (!user) {
        return <div className="conversation-list-pane"><p style={{ padding: '15px' }}>برای مشاهده پیام‌ها وارد شوید.</p></div>;
    }

    return (
        <div className="conversation-list-pane">
            <div className="conversation-list-header">
                <h3>گفتگوها</h3>
                <button onClick={() => setIsModalOpen(true)} className="new-chat-btn" title="گفتگوی جدید">
                    <i className="bi bi-plus-circle-fill"></i>
                </button>
            </div>
            <ul className="conversation-list">
                {conversations.length > 0 ? (
                    conversations.map(convo => {
                        const otherUser = getOtherParticipant(convo.participants);
                        if (!otherUser) return null;

                        return (
                            <li
                                key={convo.id}
                                className={`conversation-item ${selectedConversationId === convo.id ? 'active' : ''}`}
                                onClick={() => onSelectConversation(convo.id)}
                            >
                                <div className="convo-item-info">
                                    <span className="convo-user-name">{otherUser.full_name || otherUser.username}</span>
                                    <p className="convo-last-message">
                                        {convo.last_message ? convo.last_message.text.substring(0, 25) + '...' : 'هنوز پیامی ارسال نشده'}
                                    </p>
                                </div>
                            </li>
                        );
                    })
                ) : (
                    <p style={{ padding: '15px' }}>هنوز گفتگویی ندارید.</p>
                )}
            </ul>
            <NewConversationModal
                isOpen={isModalOpen}
                onClose={() => setIsModalOpen(false)}
                onConversationStarted={(newConvoId) => {
                    onSelectConversation(newConvoId);
                    setIsModalOpen(false);
                    // TODO: Re-fetch conversation list
                }}
            />
        </div>
    );
};

export default ConversationList;