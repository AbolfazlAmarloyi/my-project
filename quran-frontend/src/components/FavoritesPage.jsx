// src/components/FavoritesPage.jsx

import React from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import apiClient from '../api';

// This function fetches the list of favorite surahs
const fetchFavorites = async () => {
  const { data } = await apiClient.get('/quran/favorites/');
  return data.results; // Returns an array of Surah objects
};

// This function is used to remove a favorite
const toggleFavorite = async (surahId) => {
  const { data } = await apiClient.post('/quran/toggle-favorite/', { surah_id: surahId });
  return data;
};

const FavoritesPage = () => {
  const queryClient = useQueryClient();

  // Fetches the list of favorite Surah objects
  const { data: favorites, error, isLoading, isError } = useQuery({
    queryKey: ['favorites'],
    queryFn: fetchFavorites,
  });

  // Mutation for removing a favorite
  const mutation = useMutation({
    mutationFn: toggleFavorite,
    onSuccess: () => {
      // After removing, invalidate both the favorites list and the main surah list
      // so the UI stays in sync everywhere.
      queryClient.invalidateQueries({ queryKey: ['favorites'] });
      queryClient.invalidateQueries({ queryKey: ['surahs'] });
    },
    onError: (err) => {
      console.error("خطا در حذف از علاقه‌مندی‌ها:", err);
      alert("متاسفانه در حذف سوره مشکلی پیش آمد.");
    }
  });

  const handleRemoveFavorite = (surahId) => {
    mutation.mutate(surahId);
  };

  if (isLoading) {
    return <div className="loading-container">در حال بارگذاری لیست علاقه‌مندی‌ها...</div>;
  }

  if (isError) {
    return <div className="error-container">خطا در دریافت اطلاعات: {error.message}</div>;
  }

  if (!favorites || favorites.length === 0) {
    return (
      <div className="container text-center">
          <h1 className="page-title">سوره‌های مورد علاقه</h1>
          <p className="empty-message">شما هنوز سوره‌ای را به علاقه‌مندی‌های خود اضافه نکرده‌اید.</p>
      </div>
    );
  }

  return (
    <div className="container">
      <h1 className="page-title">سوره‌های مورد علاقه</h1>
      <div className="surah-list">
        {/* --- THE FIX IS HERE --- */}
        {/* We access properties directly from `favorite`, because it IS the surah object */}
        {favorites.map((favorite) => (
          <div key={favorite.id} className="surah-card">
            <Link to={`/surah/${favorite.number}`} className="surah-card-link">
              <div className="surah-info">
                <span className="surah-number">{favorite.number}</span>
                <div className="surah-names">
                  <p className="surah-name-arabic">{favorite.name}</p>
                  <p className="surah-name-persian">{favorite.persian_name} ({favorite.revelation_type === 'Meccan' ? 'مکی' : 'مدنی'})</p>
                </div>
              </div>
            </Link>
            <button
              onClick={() => handleRemoveFavorite(favorite.id)}
              className="icon-button danger"
              title="حذف از علاقه‌مندی‌ها"
              disabled={mutation.isPending}
            >
              <i className="bi bi-trash-fill"></i>
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};

export default FavoritesPage;