// src/components/SurahDetail.jsx

import React, { useState, useEffect, useCallback, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import apiClient from '../api';
import { useAuth } from '../AuthContext';

const SurahDetail = () => {
    const { surahNumber } = useParams();
    const [surah, setSurah] = useState(null);
    const [reciters, setReciters] = useState([]);
    const [selectedReciter, setSelectedReciter] = useState(null);
    const [playlist, setPlaylist] = useState([]);
    const [currentAyahIndex, setCurrentAyahIndex] = useState(0);
    const [isPlaying, setIsPlaying] = useState(false);
    
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [isFavorite, setIsFavorite] = useState(false);
    const [favoriteLoading, setFavoriteLoading] = useState(false);

    const { user, isAuthenticated } = useAuth();
    const navigate = useNavigate();
    const audioRef = useRef(null);
    const highlightedAyahRef = useRef(null);

    const checkIsFavorite = useCallback((currentSurah) => {
        if (!isAuthenticated || !user?.favorite_surahs || !currentSurah) {
            return false;
        }
        return user.favorite_surahs.some(fav => fav.number === currentSurah.number);
    }, [isAuthenticated, user]);

    // Fetch Surah Details and Reciters on component mount
    useEffect(() => {
        const fetchData = async () => {
            try {
                setLoading(true);
                setError(null);
                const [surahResponse, recitersResponse] = await Promise.all([
                    apiClient.get(`/quran/surahs/${surahNumber}/`),
                    apiClient.get('/quran/reciters/')
                ]);

                const fetchedSurah = surahResponse.data;
                setSurah(fetchedSurah);
                setIsFavorite(checkIsFavorite(fetchedSurah));

                const fetchedReciters = recitersResponse.data.results;
                setReciters(fetchedReciters);
                if (fetchedReciters.length > 0) {
                    setSelectedReciter(fetchedReciters[0].id);
                }
            } catch (err) {
                setError('خطا در دریافت اطلاعات صفحه');
                console.error("Error fetching data:", err);
            } finally {
                setLoading(false);
            }
        };
        fetchData();
    }, [surahNumber, checkIsFavorite]);

    // Fetch Playlist when reciter or surah changes
    useEffect(() => {
        if (!selectedReciter || !surahNumber) return;
        
        const fetchPlaylist = async () => {
            try {
                const response = await apiClient.get(`/quran/playlist/surah/${surahNumber}/reciter/${selectedReciter}/`);
                setPlaylist(response.data.results || []);
                setCurrentAyahIndex(0);
                setIsPlaying(false);
            } catch (err) {
                console.error("Error fetching playlist:", err);
                setPlaylist([]);
                alert("خطا در دریافت فایل‌های صوتی این قاری.");
            }
        };
        fetchPlaylist();
    }, [selectedReciter, surahNumber]);

    // Scroll to the highlighted ayah
    useEffect(() => {
        if (isPlaying) {
            highlightedAyahRef.current?.scrollIntoView({
                behavior: 'smooth',
                block: 'center'
            });
        }
    }, [currentAyahIndex, isPlaying]);

    const playNext = useCallback(() => {
        if (currentAyahIndex < playlist.length - 1) {
            setCurrentAyahIndex(prevIndex => prevIndex + 1);
        } else {
            setIsPlaying(false);
        }
    }, [currentAyahIndex, playlist.length]);

    // Audio player logic
    useEffect(() => {
        const audio = audioRef.current;
        if (!audio) return;

        if (isPlaying && playlist.length > 0 && playlist[currentAyahIndex]) {
            // Set the source and load it before playing
            audio.src = playlist[currentAyahIndex].audio_file_url;
            audio.load();
            audio.play().catch(e => console.error("Audio play failed:", e));
        } else {
            audio.pause();
        }
    }, [currentAyahIndex, isPlaying, playlist]);

    const handleToggleFavorite = async () => {
        if (!isAuthenticated) {
            navigate('/login', { state: { message: "برای افزودن به علاقه‌مندی‌ها، ابتدا وارد شوید." } });
            return;
        }
        if (!surah) return;
        setFavoriteLoading(true);
        try {
            const response = await apiClient.post('/quran/toggle-favorite/', { surah_id: surah.id });
            setIsFavorite(response.data.status === 'added');
        } catch (err) {
            console.error("Favorite toggle error", err);
            alert("خطایی رخ داد.");
        } finally {
            setFavoriteLoading(false);
        }
    };

    if (loading) {
        return <div className="loading-spinner">درحال بارگذاری...</div>;
    }
    if (error && !surah) {
        return <div className="error-message">{error}</div>;
    }
    if (!surah) {
        return <div className="page-container">سوره یافت نشد.</div>;
    }

    return (
        <div className="page-container surah-detail-page">
            <div className="surah-detail-header card">
                <div className="surah-detail-title">
                    <h1>{surah.name}</h1>
                    <h2>{surah.translation_farsi}</h2>
                </div>
                <div className="surah-detail-info">
                    <span>{surah.revelation_place}</span>
                    <span>•</span>
                    <span>{surah.ayahs.length} آیه</span>
                </div>
                <button onClick={handleToggleFavorite} className="favorite-button" disabled={favoriteLoading}>
                    <i className={`bi ${isFavorite ? 'bi-heart-fill' : 'bi-heart'}`}></i>
                    {favoriteLoading ? 'صبر کنید...' : (isFavorite ? 'حذف از علاقه‌مندی‌ها' : 'افزودن به علاقه‌مندی‌ها')}
                </button>
            </div>

            <div className="audio-player-card card">
                <div className="reciter-selector">
                    <label htmlFor="reciter">انتخاب قاری:</label>
                    <select id="reciter" value={selectedReciter || ''} onChange={e => setSelectedReciter(e.target.value)}>
                        {reciters.map(reciter => (
                            <option key={reciter.id} value={reciter.id}>{reciter.name}</option>
                        ))}
                    </select>
                </div>
                <div className="player-controls">
                    <button onClick={() => setIsPlaying(!isPlaying)} disabled={!playlist.length}>
                        <i className={`bi ${isPlaying ? 'bi-pause-circle-fill' : 'bi-play-circle-fill'}`}></i>
                    </button>
                    <div className="current-ayah-info">
                        {playlist.length > 0 ? `در حال پخش: آیه ${playlist[currentAyahIndex]?.ayah_number}` : 'فایل صوتی برای این قاری موجود نیست'}
                    </div>
                </div>
                <audio
                    ref={audioRef}
                    onEnded={playNext}
                    onPlay={() => setIsPlaying(true)}
                    onPause={() => setIsPlaying(false)}
                    // We set the src dynamically in the useEffect hook
                />
            </div>

            <div className="ayah-list">
                <div className="bismillah-header">
                    بِسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ
                </div>
                {surah.ayahs.map((ayah, index) => (
                    <div
                        key={ayah.number_in_surah}
                        ref={index === currentAyahIndex ? highlightedAyahRef : null}
                        className={`ayah-card card ${index === currentAyahIndex && isPlaying ? 'highlight' : ''}`}
                    >
                        <p className="ayah-arabic">{ayah.text_arabic} ({ayah.number_in_surah})</p>
                        <p className="ayah-farsi">{ayah.text_farsi}</p>
                    </div>
                ))}
            </div>
        </div>
    );
};

export default SurahDetail;