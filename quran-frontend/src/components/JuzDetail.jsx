// src/components/JuzDetail.jsx
import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import api from '../api';

function JuzDetail() {
  const { juzNumber } = useParams();
  const [ayahs, setAyahs] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchJuz = async () => {
      setIsLoading(true);
      setError(null);
      try {
        const response = await api.get(`/juz/${juzNumber}/`);
        setAyahs(response.data.results || response.data); 
      } catch (err) {
        setError("خطا در دریافت اطلاعات جزء.");
        console.error("Error fetching Juz details:", err);
      } finally {
        setIsLoading(false);
      }
    };
    fetchJuz();
  }, [juzNumber]);

  if (isLoading) {
    return <div className="loading">در حال بارگذاری آیات...</div>;
  }
  
  if (error) {
    return <div className="error-container">{error}</div>;
  }

  return (
    <div className="page-container">
      <div className="surah-header">
        <h2>جزء {juzNumber}</h2>
        <Link to="/" className="back-link"> &larr; بازگشت به لیست</Link>
      </div>

      <div className="ayah-list">
        {ayahs.map((ayah) => (
          <div key={ayah.id} className="ayah-container">
            <p className="ayah-text">{ayah.text_uthmani} ({ayah.verse_number})</p>
            <p className="ayah-translation">{ayah.translation_fa}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

export default JuzDetail;