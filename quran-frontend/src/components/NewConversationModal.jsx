// src/components/NewConversationModal.jsx

import React, { useState, useEffect } from 'react';
import apiClient from '../api';

const NewConversationModal = ({ isOpen, onClose, onConversationStarted }) => {
    const [teachers, setTeachers] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        if (isOpen) {
            const fetchTeachers = async () => {
                try {
                    setLoading(true);
                    setError('');
                    const response = await apiClient.get('/quran/teachers/');
                    setTeachers(response.data.results);
                } catch (err) {
                    setError('خطا در دریافت لیست اساتید.');
                    console.error('Fetch teachers error:', err);
                } finally {
                    setLoading(false);
                }
            };
            fetchTeachers();
        }
    }, [isOpen]);

    const handleStartConversation = async (teacherId) => {
        try {
            // یک پیام اولیه برای شروع گفتگو ارسال می‌کنیم
            const response = await apiClient.post('/quran/messages/send/', {
                recipient_id: teacherId,
                text: "سلام استاد",
            });
            // آی‌دی گفتگوی جدید را به والد پاس می‌دهیم
            onConversationStarted(response.data.conversation);
        } catch (err) {
            console.error('Start conversation error:', err);
            setError('خطا در شروع گفتگو.');
        }
    };

    if (!isOpen) {
        return null;
    }

    return (
        <div className="modal-overlay" onClick={onClose}>
            <div className="modal-content" onClick={e => e.stopPropagation()}>
                <div className="modal-header">
                    <h2>شروع گفتگوی جدید</h2>
                    <button onClick={onClose} className="close-btn">&times;</button>
                </div>
                <div className="modal-body">
                    {loading && <div className="loading-spinner"></div>}
                    {error && <div className="error-message">{error}</div>}
                    <p>برای شروع گفتگو، یکی از اساتید خود را انتخاب کنید:</p>
                    <ul className="teacher-list">
                        {teachers.map(teacher => (
                            <li key={teacher.id} onClick={() => handleStartConversation(teacher.id)}>
                                {teacher.full_name || teacher.username}
                            </li>
                        ))}
                    </ul>
                </div>
            </div>
        </div>
    );
};

export default NewConversationModal;