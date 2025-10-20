// src/components/MessengerPage.jsx

import React, { useState } from 'react';
import ConversationList from './ConversationList';
import ConversationDetail from './ConversationDetail';

const MessengerPage = () => {
    const [selectedConversationId, setSelectedConversationId] = useState(null);

    return (
        <div className="page-container">
            <h2 className="page-title">پیام‌رسان</h2>
            <div className="messenger-layout card">
                <ConversationList
                    selectedConversationId={selectedConversationId}
                    onSelectConversation={setSelectedConversationId}
                />
                <ConversationDetail
                    conversationId={selectedConversationId}
                />
            </div>
        </div>
    );
};

export default MessengerPage;