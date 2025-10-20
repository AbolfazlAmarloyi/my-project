// src/components/SurahList.jsx

import React from 'react';
import { Link } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import apiClient from '../api';
import { useAuth } from '../AuthContext';

// تابع برای دریافت لیست سوره‌ها
const fetchSurahs = async (ordering, searchTerm) => {
  const { data } = await apiClient.get('/quran/surahs/', {
    params: {
      ordering: ordering,
      search: searchTerm,
    },
  });
  return data.results;
};

// تابع برای افزودن/حذف از علاقه‌مندی‌ها
const toggleFavorite = async (surahId) => {
  const { data } = await apiClient.post('/quran/toggle-favorite/', { surah_id: surahId });
  return data;
};

const SurahList = ({ ordering, searchTerm }) => {
  const { user } = useAuth();
  const queryClient = useQueryClient();

  const { data: surahs, isLoading, isError, error } = useQuery({
    queryKey: ['surahs', ordering, searchTerm],
    queryFn: () => fetchSurahs(ordering, searchTerm),
  });

  const favoriteMutation = useMutation({
    mutationFn: toggleFavorite,
    // ---  تغییر اصلی اینجاست ---
    onSuccess: (data, surahId) => {
      // بعد از موفقیت، به جای refetch کردن کل لیست،
      // به صورت دستی کش را آپدیت می‌کنیم.
      queryClient.setQueryData(['surahs', ordering, searchTerm], (oldData) => {
        // اگر داده‌ی قدیمی وجود نداشت، کاری نکن
        if (!oldData) return oldData;

        // یک آرایه جدید می‌سازیم و سوره مورد نظر را در آن آپدیت می‌کنیم
        return oldData.map(surah =>
          surah.id === surahId
            ? { ...surah, is_favorite: !surah.is_favorite } // وضعیت is_favorite را برعکس می‌کنیم
            : surah
        );
      });

      // لیست صفحه علاقه‌مندی‌ها را هم نامعتبر می‌کنیم تا اگر کاربر به آن صفحه رفت، آپدیت باشد
      queryClient.invalidateQueries({ queryKey: ['favorites'] });
    },
    onError: (err) => {
      console.error("Favorite toggle error:", err);
      alert("خطا در تغییر وضعیت علاقه‌مندی.");
    },
  });

  const handleToggleFavorite = (surahId, event) => {
    event.preventDefault();
    if (!user) {
      alert("برای افزودن به علاقه‌مندی‌ها، ابتدا باید وارد شوید.");
      return;
    }
    // surahId به عنوان 'variables' به onSuccess پاس داده می‌شود
    favoriteMutation.mutate(surahId);
  };

  if (isLoading) {
    return <div className="loading-container">در حال بارگذاری سوره‌ها...</div>;
  }

  if (isError) {
    return <div className="error-container">خطا در دریافت اطلاعات: {error.message}</div>;
  }

  return (
    <div className="surah-list">
      {surahs.map((surah) => (
        <Link to={`/surah/${surah.number}`} key={surah.id} className="surah-card-link">
          <div className="surah-card">
            <div className="surah-info">
              <span className="surah-number">{surah.number}</span>
              <div className="surah-names">
                <p className="surah-name-arabic">{surah.name}</p>
                <p className="surah-name-persian">
                  {surah.persian_name} ({surah.revelation_type === 'Meccan' ? 'مکی' : 'مدنی'})
                </p>
              </div>
            </div>
            {user && (
              <button
                className="icon-button favorite-button"
                title={surah.is_favorite ? "حذف از علاقه‌مندی‌ها" : "افزودن به علاقه‌مندی‌ها"}
                onClick={(e) => handleToggleFavorite(surah.id, e)}
                disabled={favoriteMutation.isPending}
              >
                <i className={`bi ${surah.is_favorite ? 'bi-heart-fill favorite' : 'bi-heart'}`}></i>
              </button>
            )}
          </div>
        </Link>
      ))}
    </div>
  );
};

export default SurahList;