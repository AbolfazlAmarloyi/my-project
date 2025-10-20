// src/components/HomePage.jsx

import React from 'react';
import { Link } from 'react-router-dom';

function HomePage() {
  return (
    <div className="home-page">
      <section className="hero-section">
        <div className="hero-content">
          <h1>به دارالقرآن آنلاین خوش آمدید</h1>
          <p>مرکز جامع آموزش، پژوهش و انس با قرآن کریم</p>
          <Link to="/surahs" className="cta-button">مشاهده فهرست سوره‌ها</Link>
        </div>
      </section>

      <section className="features-section">
        <h2>امکانات و خدمات ما</h2>
        <div className="features-grid">
          <Link to="/surahs" className="feature-card">
            <i className="bi bi-book-fill"></i>
            <h3>قرآن کریم</h3>
            <p>دسترسی به متن کامل قرآن همراه با صوت قاریان برجسته و ترجمه روان.</p>
          </Link>
          <Link to="/courses" className="feature-card">
            <i className="bi bi-collection-fill"></i>
            <h3>دوره‌های آموزشی</h3>
            <p>ثبت‌نام در دوره‌های متنوع حضوری شامل تجوید، حفظ، روخوانی و مفاهیم.</p>
          </Link>
          <Link to="/library" className="feature-card">
            <i className="bi bi-archive-fill"></i>
            <h3>کتابخانه دیجیتال</h3>
            <p>مجموعه‌ای غنی از کتب تفسیری، ادعیه و منابع معتبر اسلامی.</p>
          </Link>
          <Link to="/competitions" className="feature-card">
            <i className="bi bi-trophy-fill"></i>
            <h3>مسابقات آنلاین</h3>
            <p>دانش قرآنی خود را با شرکت در آزمون‌ها و مسابقات آنلاین ما بسنجید.</p>
          </Link>
        </div>
      </section>

      <section className="cta-section">
        <h2>به جامعه قرآنی ما بپیوندید</h2>
        <p>با ایجاد حساب کاربری، به امکانات ویژه‌ای مانند علاقه‌مندی‌ها، پروفایل شخصی و ثبت‌نام در دوره‌ها دسترسی خواهید داشت.</p>
        <Link to="/register" className="cta-button">ایجاد حساب کاربری</Link>
      </section>
    </div>
  );
}

export default HomePage;