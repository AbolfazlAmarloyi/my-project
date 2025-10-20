// src/components/CompetitionDetailPage.jsx

import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import api from '../api';
import { useAuth } from '../AuthContext';

function CompetitionDetailPage() {
  const { competitionId } = useParams();
  const [competition, setCompetition] = useState(null);
  const [answers, setAnswers] = useState({});
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [submissionResult, setSubmissionResult] = useState(null);
  const { isAuthenticated } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    const fetchCompetition = async () => {
      setIsLoading(true);
      setError(null);
      try {
        const response = await api.get(`/competitions/${competitionId}/`);
        setCompetition(response.data);
        document.title = response.data.title;
      } catch (err) {
        setError('خطا در دریافت اطلاعات مسابقه.');
        console.error("Error fetching competition details:", err);
      } finally {
        setIsLoading(false);
      }
    };

    fetchCompetition();
  }, [competitionId]);

  const handleOptionChange = (questionId, optionId) => {
    setAnswers(prev => ({
      ...prev,
      [questionId]: optionId
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!isAuthenticated) {
      alert("برای شرکت در مسابقه، لطفاً ابتدا وارد شوید.");
      navigate('/login');
      return;
    }
    
    setError(null);
    setIsLoading(true);
    
    try {
      const response = await api.post('/competitions/submit/', {
        competition_id: competitionId,
        answers: answers
      });
      setSubmissionResult(response.data);
    } catch (err) {
      setError(err.response?.data?.error || 'خطا در ارسال پاسخ‌ها.');
      console.error("Error submitting competition:", err);
    } finally {
        setIsLoading(false);
    }
  };

  if (isLoading) {
    return <div className="loading">در حال بارگذاری...</div>;
  }

  if (error) {
    return <div className="error-container">{error}</div>;
  }
  
  if (submissionResult) {
    return (
        <div className="competition-result">
            <h2>نتیجه آزمون</h2>
            <p>امتیاز شما: {submissionResult.score} از {submissionResult.total_questions}</p>
            <p>{submissionResult.message}</p>
            <button onClick={() => navigate('/competitions')} className="back-btn">بازگشت به لیست مسابقات</button>
        </div>
    );
  }

  if (!competition) {
    return <div className="no-results">مسابقه یافت نشد.</div>;
  }

  return (
    <div className="competition-detail-page">
      <h2 className="page-title">{competition.title}</h2>
      <p className="competition-description">{competition.description}</p>
      
      <form onSubmit={handleSubmit} className="competition-form">
        {/* Check if competition.questions exists before mapping */}
        {competition.questions && competition.questions.map((q, index) => (
          <div key={q.id} className="question-block">
            <p className="question-text">{index + 1}. {q.text}</p>
            <div className="options-group">
              {/* FIX: Check if q.options is an array before mapping */}
              {Array.isArray(q.options) && q.options.map(opt => (
                <label key={opt.id} className="option-label">
                  <input
                    type="radio"
                    name={`question_${q.id}`}
                    value={opt.id}
                    onChange={() => handleOptionChange(q.id, opt.id)}
                    checked={answers[q.id] === opt.id}
                  />
                  {opt.text}
                </label>
              ))}
            </div>
          </div>
        ))}
        <button type="submit" className="submit-btn" disabled={isLoading}>
          {isLoading ? 'در حال ارسال...' : 'ارسال پاسخ‌ها و مشاهده نتیجه'}
        </button>
      </form>
    </div>
  );
}

export default CompetitionDetailPage;