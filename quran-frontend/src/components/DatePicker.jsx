// src/components/DatePicker.jsx

import React, { useState, useEffect } from 'react';

const DatePicker = ({ onChange, required = false }) => {
  // تاریخ جلالی به میلادی نیاز به کتابخانه دارد، فعلاً از سال شمسی استفاده می‌کنیم
  const currentShamsiYear = new Date().getFullYear() - 621;
  const [date, setDate] = useState({ day: '', month: '', year: '' });

  useEffect(() => {
    // فقط زمانی تاریخ را ارسال کن که هر سه فیلد پر شده باشند
    if (date.year && date.month && date.day) {
      // فرمت خروجی: 1375/05/14
      onChange(`${date.year}/${String(date.month).padStart(2, '0')}/${String(date.day).padStart(2, '0')}`);
    }
  }, [date, onChange]);

  const handleDateChange = (e) => {
    const { name, value } = e.target;
    setDate(prev => ({ ...prev, [name]: value }));
  };

  const years = Array.from({ length: 81 }, (_, i) => currentShamsiYear - 80 + i).reverse();
  const months = Array.from({ length: 12 }, (_, i) => i + 1);
  const days = Array.from({ length: 31 }, (_, i) => i + 1);

  return (
    <div className="date-picker-container">
      <select name="day" value={date.day} onChange={handleDateChange} required={required}>
        <option value="">روز</option>
        {days.map(d => <option key={d} value={d}>{d}</option>)}
      </select>
      <select name="month" value={date.month} onChange={handleDateChange} required={required}>
        <option value="">ماه</option>
        {months.map(m => <option key={m} value={m}>{m}</option>)}
      </select>
      <select name="year" value={date.year} onChange={handleDateChange} required={required}>
        <option value="">سال</option>
        {years.map(y => <option key={y} value={y}>{y}</option>)}
      </select>
    </div>
  );
};

export default DatePicker;