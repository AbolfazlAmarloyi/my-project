// src/components/JuzList.jsx
import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';

function JuzList() {
  const [juzList, setJuzList] = useState([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // API جدیدی که برای لیست جزءها ساختیم را فراخوانی می‌کنیم
    fetch('http://127.0.0.1:8000/api/juz/')
      .then(res => res.json())
      .then(data => {
        setJuzList(data);
        setIsLoading(false);
      })
      .catch(error => {
        console.error("Error fetching Juz list:", error);
        setIsLoading(false);
      });
  }, []);

  if (isLoading) {
    return <p style={{ textAlign: 'center' }}>در حال بارگذاری لیست جزء‌ها...</p>;
  }

  return (
    <div className="surah-list-container">
      {juzList.map(juz => (
        <Link to={`/juz/${juz.juz_number}`} key={juz.juz_number} className="surah-item">
          <div className="surah-info">
            <span className="surah-number">{juz.juz_number}</span>
            <div className="surah-name">جزء {juz.juz_number}</div>
          </div>
          <div className="surah-meta">
            <i className="bi bi-chevron-left"></i>
          </div>
        </Link>
      ))}
    </div>
  );
}

export default JuzList;