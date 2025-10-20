// src/components/CompetitionListPage.jsx

import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import api from '../api';

function CompetitionListPage() {
  const [competitions, setCompetitions] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    document.title = 'مسابقات آنلاین';
    const fetchCompetitions = async () => {
      setIsLoading(true);
      setError(null);
      try {
        const response = await api.get('/competitions/');
        if (response.data && Array.isArray(response.data.results)) {
          setCompetitions(response.data.results);
        } else if (Array.isArray(response.data)) {
          setCompetitions(response.data);
        } else {
          throw new Error("فرمت داده‌های دریافتی نامعتبر است.");
        }
      } catch (err) {
        setError('خطا در دریافت لیست مسابقات.');
        console.error("Error fetching competitions:", err);
      } finally {
        setIsLoading(false);
      }
    };

    fetchCompetitions();
  }, []);

  if (isLoading) {
    return <div className="loading">در حال بارگذاری مسابقات...</div>;
  }

  if (error) {
    return <div className="error-container">{error}</div>;
  }

  return (
    <div className="page-container">
      <h2 className="page-title">مسابقات فعال</h2>
      <div className="competition-list">
        {competitions.length > 0 ? (
          competitions.map(comp => (
            <Link to={`/competition/${comp.id}`} key={comp.id} className="competition-card">
              <h3>{comp.title}</h3>
              <p>{comp.description}</p>
              <div className="details-link">
                شرکت در مسابقه &larr;
              </div>
            </Link>
          ))
        ) : (
          <p className="no-results">در حال حاضر مسابقه فعالی وجود ندارد.</p>
        )}
      </div>
    </div>
  );
}

export default CompetitionListPage;