// src/components/TeacherHomeworkDetail.jsx

import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import apiClient from '../api';
import './TeacherHomework.css';

const TeacherHomeworkDetail = () => {
  const { homeworkId } = useParams();
  const [submissions, setSubmissions] = useState([]);
  const [homework, setHomework] = useState(null);
  const [loading, setLoading] = useState(true);
  
  // State for grading
  const [currentSubmission, setCurrentSubmission] = useState(null);
  const [grade, setGrade] = useState('');
  const [feedback, setFeedback] = useState('');

  useEffect(() => {
    const fetchData = async () => {
      try {
        // We assume a new endpoint to get homework details for the teacher
        // Or we can get it from the submissions data
        const subResponse = await apiClient.get(`/teacher/homeworks/${homeworkId}/submissions/`);
        setSubmissions(subResponse.data.results || subResponse.data); // Adjust based on pagination
        if (subResponse.data.results?.length > 0) {
            // A bit of a hack: getting homework title from the first submission
            setHomework({title: subResponse.data.results[0].homework_title});
        }
      } catch (error) {
        console.error('Failed to fetch homework data', error);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [homeworkId]);
  
  const handleGradeSubmit = async (e) => {
      e.preventDefault();
      if (!currentSubmission) return;

      try {
          const response = await apiClient.post(`/teacher/submissions/${currentSubmission.id}/grade/`, {
              grade,
              feedback
          });
          // Update submission in the list with new data
          setSubmissions(submissions.map(s => s.id === currentSubmission.id ? response.data : s));
          // Close modal/form
          setCurrentSubmission(null);
          setGrade('');
          setFeedback('');

      } catch (error) {
          console.error("Failed to submit grade", error);
          alert("خطا در ثبت نمره!");
      }
  }

  if (loading) return <p>در حال بارگذاری پاسخ‌ها...</p>;

  return (
    <div className="homework-detail-container">
      <h2>پاسخ‌های تکلیف: {homework?.title || '...'}</h2>
      <table className="submissions-table">
        <thead>
          <tr>
            <th>قرآن‌آموز</th>
            <th>تاریخ ارسال</th>
            <th>نمره</th>
            <th>عملیات</th>
          </tr>
        </thead>
        <tbody>
          {submissions.map(sub => (
            <tr key={sub.id}>
              <td>{sub.student_name}</td>
              <td>{new Date(sub.submitted_at).toLocaleDateString('fa-IR')}</td>
              <td>{sub.grade || 'نمره داده نشده'}</td>
              <td>
                <button onClick={() => {
                  setCurrentSubmission(sub);
                  setGrade(sub.grade || '');
                  setFeedback(sub.feedback || '');
                }}>
                  مشاهده و نمره‌دهی
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      {currentSubmission && (
          <div className="modal-backdrop">
            <div className="modal">
                <h3>نمره‌دهی به پاسخ {currentSubmission.student_name}</h3>
                <p><strong>متن پاسخ:</strong> {currentSubmission.content || "فایلی ارسال شده است."}</p>
                
                <form onSubmit={handleGradeSubmit}>
                    <div className="form-group">
                        <label htmlFor="grade">نمره</label>
                        <input 
                            type="text" 
                            id="grade"
                            value={grade} 
                            onChange={e => setGrade(e.target.value)}
                            required
                        />
                    </div>
                     <div className="form-group">
                        <label htmlFor="feedback">بازخورد</label>
                        <textarea 
                            id="feedback"
                            value={feedback} 
                            onChange={e => setFeedback(e.target.value)}
                        />
                    </div>
                    <div className="modal-actions">
                        <button type="submit" className="btn-primary">ثبت نمره</button>
                        <button type="button" onClick={() => setCurrentSubmission(null)}>انصراف</button>
                    </div>
                </form>
            </div>
          </div>
      )}
    </div>
  );
};

export default TeacherHomeworkDetail;