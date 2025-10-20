// src/components/CourseRegistrationModal.jsx

import React, { useState, useCallback } from 'react'; // <-- ۱. useCallback را ایمپورت کنید
import apiClient from '../api';
import DatePicker from './DatePicker';

const CourseRegistrationModal = ({ courseTitle, onSubmit, onClose, isSubmitting }) => {
  const [formData, setFormData] = useState({
    full_name: '',
    national_id: '',
    birth_date_shamsi: '',
    father_name: '',
    current_level: '',
  });
  const [mobileNumber, setMobileNumber] = useState('');
  const [verificationCode, setVerificationCode] = useState('');
  const [isCodeSent, setIsCodeSent] = useState(false);
  const [verificationError, setVerificationError] = useState('');

  const handleFormDataChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };
  
  // --- ۲. تابع را با useCallback بهینه کنید ---
  const handleDateChange = useCallback((date) => {
    setFormData(prev => ({ ...prev, birth_date_shamsi: date }));
  }, []); // dependency خالی یعنی تابع هرگز تغییر نمی‌کند
  // ------------------------------------------

  const handleSendCode = async () => {
    if (mobileNumber.length < 10) {
        setVerificationError('شماره موبایل باید ۱۰ رقم باشد (بدون صفر اول).');
        return;
    }
    setVerificationError('');
    try {
        const fullNumber = `+98${mobileNumber}`;
        await apiClient.post('/quran/send-verification-code/', { mobile_number: fullNumber });
        setIsCodeSent(true);
        alert('کد تایید با موفقیت به کنسول سرور جنگو ارسال شد. لطفاً ترمینال خود را بررسی کنید.');
    } catch (error) {
        console.error("Error sending verification code:", error);
        setVerificationError('خطا در ارسال کد. لطفاً دوباره تلاش کنید.');
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!isCodeSent) {
        alert('لطفاً ابتدا شماره موبایل خود را تایید کنید.');
        return;
    }
    const completeData = {
        ...formData,
        mobile_number: `+98${mobileNumber}`,
        verification_code: verificationCode,
    };
    onSubmit(completeData);
  };

  return (
    <div className="modal-overlay show">
      <div className="modal-content">
        <div className="modal-header">
          <h2>ثبت‌نام در دوره: {courseTitle}</h2>
          <button onClick={onClose} className="modal-close-button">&times;</button>
        </div>
        <form onSubmit={handleSubmit} className="modal-form">
          <div className="form-group">
            <label htmlFor="full_name">نام و نام خانوادگی</label>
            <input type="text" id="full_name" name="full_name" value={formData.full_name} onChange={handleFormDataChange} required />
          </div>
          <div className="form-group">
            <label htmlFor="national_id">کد ملی</label>
            <input type="text" id="national_id" name="national_id" value={formData.national_id} onChange={handleFormDataChange} required />
          </div>
          <div className="form-group">
            <label>تاریخ تولد</label>
            {/* --- ۳. از تابع بهینه شده استفاده کنید --- */}
            <DatePicker 
              required={true}
              onChange={handleDateChange} 
            />
          </div>
          <div className="form-group">
            <label htmlFor="mobile_number">شماره تماس</label>
            <div className="phone-input-group">
              <span className="phone-prefix">+98</span>
              <input 
                type="tel" 
                id="mobile_number" 
                name="mobile_number" 
                placeholder="9123456789"
                value={mobileNumber}
                onChange={e => setMobileNumber(e.target.value)}
                required 
                disabled={isCodeSent}
              />
              <button type="button" onClick={handleSendCode} disabled={isCodeSent}>
                {isCodeSent ? 'ارسال شد' : 'ارسال کد'}
              </button>
            </div>
            {verificationError && <p className="error-text">{verificationError}</p>}
          </div>
          {isCodeSent && (
            <div className="form-group">
              <label htmlFor="verification_code">کد تایید</label>
              <input
                type="text"
                id="verification_code"
                name="verification_code"
                value={verificationCode}
                onChange={(e) => setVerificationCode(e.target.value)}
                placeholder="کد ارسال شده را وارد کنید"
                required
              />
            </div>
          )}
          <div className="form-group">
            <label htmlFor="father_name">نام پدر</label>
            <input type="text" id="father_name" name="father_name" value={formData.father_name} onChange={handleFormDataChange} required />
          </div>
          <div className="form-group">
            <label htmlFor="current_level">سطح فعلی (مثال: حفظ جز ۳۰)</label>
            <input type="text" id="current_level" name="current_level" value={formData.current_level} onChange={handleFormDataChange} required />
          </div>
          <div className="form-actions">
            <button type="button" className="button secondary" onClick={onClose}>انصراف</button>
            <button type="submit" className="button" disabled={isSubmitting || !isCodeSent}>
              {isSubmitting ? 'در حال ارسال...' : 'تکمیل ثبت‌نام'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default CourseRegistrationModal;