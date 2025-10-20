// src/components/BookCollectionDetail.jsx

import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import apiClient from '../api';

const BookCollectionDetail = () => {
    const { collectionId } = useParams();
    const [collection, setCollection] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        const fetchCollectionDetails = async () => {
            try {
                setLoading(true);
                // --- آدرس API با افزودن /quran اصلاح شد ---
                const response = await apiClient.get(`/quran/book-collections/${collectionId}/`);
                setCollection(response.data);
                setError(null);
            } catch (err) {
                setError('خطا در دریافت اطلاعات مجموعه.');
                console.error('Error fetching collection details:', err);
            } finally {
                setLoading(false);
            }
        };

        fetchCollectionDetails();
    }, [collectionId]);

    if (loading) {
        return <div className="loading-spinner">درحال بارگذاری...</div>;
    }

    if (error) {
        return <div className="error-message">{error}</div>;
    }

    if (!collection) {
        return <div className="page-container">مجموعه مورد نظر یافت نشد.</div>;
    }

    return (
        <div className="page-container">
            <div className="collection-detail-header card">
                {collection.cover_image && <img src={collection.cover_image} alt={collection.title} />}
                <div>
                    <h1>{collection.title}</h1>
                    <p>{collection.description}</p>
                </div>
            </div>

            <h2 className="page-title">کتاب‌های این مجموعه</h2>
            <div className="book-list-grid">
                {collection.books && collection.books.length > 0 ? (
                    collection.books.map(book => (
                        <div key={book.id} className="book-card card">
                            {book.cover_image && <img src={book.cover_image} alt={book.title} className="book-cover" />}
                            <h3>{book.title}</h3>
                            <a href={book.file} target="_blank" rel="noopener noreferrer" className="submit-btn">
                                دانلود کتاب
                            </a>
                        </div>
                    ))
                ) : (
                    <p>هیچ کتابی در این مجموعه یافت نشد.</p>
                )}
            </div>
        </div>
    );
};

export default BookCollectionDetail;