// src/components/LibraryPage.jsx

import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import apiClient from '../api';

const LibraryPage = () => {
    const [collections, setCollections] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        const fetchCollections = async () => {
            try {
                setLoading(true);
                // آدرس API صحیح برای دریافت مجموعه‌های کتاب
                const response = await apiClient.get('/quran/book-collections/');
                setCollections(response.data.results);
                setError(null);
            } catch (err) {
                setError('خطا در دریافت اطلاعات کتابخانه.');
                console.error('Error fetching book collections:', err);
            } finally {
                setLoading(false);
            }
        };

        fetchCollections();
    }, []);

    if (loading) {
        return <div className="loading-spinner">درحال بارگذاری کتابخانه...</div>;
    }

    if (error) {
        return <div className="error-message">{error}</div>;
    }

    return (
        <div className="page-container">
            <h2 className="page-title">کتابخانه اسلامی</h2>
            <div className="library-grid">
                {collections.length > 0 ? (
                    collections.map(collection => (
                        <Link to={`/library/${collection.id}`} key={collection.id} className="collection-card card">
                            {collection.cover_image && <img src={collection.cover_image} alt={collection.title} className="collection-cover" />}
                            <div className="collection-info">
                                <h3>{collection.title}</h3>
                                <p>{collection.description.substring(0, 90)}...</p>
                            </div>
                        </Link>
                    ))
                ) : (
                    <p>در حال حاضر هیچ مجموعه‌ای در کتابخانه وجود ندارد.</p>
                )}
            </div>
        </div>
    );
};

export default LibraryPage;