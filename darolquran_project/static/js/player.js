// static/js/player.js (نسخه نهایی و اصلاح شده)
document.addEventListener('DOMContentLoaded', function() {
    // --- عناصر DOM ---
    const mainAudio = document.getElementById('main-audio-element');
    const mainPlayPauseBtn = document.getElementById('main-play-pause-btn');
    const nextBtn = document.getElementById('next-btn');
    const prevBtn = document.getElementById('prev-btn');
    const nowPlayingTitle = document.getElementById('now-playing-title');
    const progressBar = document.getElementById('progress-bar');
    const progressContainer = document.getElementById('progress-container');
    const timeDisplay = document.getElementById('time-display');
    const allAyahButtons = document.querySelectorAll('.play-ayah-btn');
    const basmalaPlayBtn = document.getElementById('play-basmala-btn');

    // اگر هیچ دکمه پخشی وجود نداشت، اسکریپت را متوقف کن
    if (allAyahButtons.length === 0) {
        return;
    }

    // ساخت پلی‌لیست از تمام آیات
    const playlist = Array.from(allAyahButtons).map(btn => ({
        src: btn.dataset.src,
        title: btn.dataset.title,
        element: btn.closest('.ayah'),
        button: btn
    }));
    let currentTrackIndex = -1;

    // --- توابع ---
    function playTrack(index) {
        // ریست کردن هایلایت و دکمه قبلی
        if (currentTrackIndex > -1) {
            playlist[currentTrackIndex].element.classList.remove('playing');
            playlist[currentTrackIndex].button.classList.remove('is-playing');
        }

        if (index >= 0 && index < playlist.length) {
            currentTrackIndex = index;
            const track = playlist[index];
            
            mainAudio.src = track.src;
            nowPlayingTitle.textContent = track.title;
            mainAudio.play();
            
            // هایلایت کردن آیه و دکمه فعلی
            track.element.classList.add('playing');
            track.button.classList.add('is-playing');
            track.element.scrollIntoView({ behavior: 'smooth', block: 'center' });
        } else {
            // اگر پلی‌لیست تمام شد
            currentTrackIndex = -1;
            mainAudio.pause();
            nowPlayingTitle.textContent = "پخش تمام شد";
        }
    }

    function updatePlayPauseIcons() {
        mainPlayPauseBtn.innerHTML = mainAudio.paused ? '<i class="bi bi-play-fill"></i>' : '<i class="bi bi-pause-fill"></i>';
        playlist.forEach((track, index) => {
            if (index === currentTrackIndex) {
                track.button.innerHTML = mainAudio.paused ? '<i class="bi bi-play-fill"></i>' : '<i class="bi bi-pause-fill"></i>';
            } else {
                track.button.innerHTML = '<i class="bi bi-play-fill"></i>';
            }
        });
    }

    function formatTime(seconds) {
        const minutes = Math.floor(seconds / 60);
        const secs = Math.floor(seconds % 60);
        return `${minutes}:${secs < 10 ? '0' : ''}${secs}`;
    }

    // --- رویدادها (Event Listeners) ---
    playlist.forEach((track, index) => {
        track.button.addEventListener('click', () => {
            if (index === currentTrackIndex && !mainAudio.paused) {
                mainAudio.pause();
            } else {
                playTrack(index);
            }
        });
    });

    mainPlayPauseBtn.addEventListener('click', () => {
        if (mainAudio.src && !mainAudio.paused) {
            mainAudio.pause();
        } else {
            playTrack(currentTrackIndex === -1 ? 0 : currentTrackIndex);
        }
    });

    nextBtn.addEventListener('click', () => playTrack(currentTrackIndex + 1));
    prevBtn.addEventListener('click', () => playTrack(currentTrackIndex - 1));
    mainAudio.addEventListener('ended', () => nextBtn.click());
    mainAudio.addEventListener('play', updatePlayPauseIcons);
    mainAudio.addEventListener('pause', updatePlayPauseIcons);

    mainAudio.addEventListener('timeupdate', () => {
        if (mainAudio.duration) {
            progressBar.style.width = `${(mainAudio.currentTime / mainAudio.duration) * 100}%`;
            timeDisplay.textContent = `${formatTime(mainAudio.currentTime)} / ${formatTime(mainAudio.duration)}`;
        }
    });

    mainAudio.addEventListener('loadedmetadata', () => {
        if(mainAudio.duration) {
            timeDisplay.textContent = `0:00 / ${formatTime(mainAudio.duration)}`;
        }
    });

    progressContainer.addEventListener('click', (e) => {
        if (mainAudio.duration) {
            const width = progressContainer.clientWidth;
            const clickX = e.offsetX;
            mainAudio.currentTime = (clickX / width) * mainAudio.duration;
        }
    });
    // --- رویدادهای مربوط به دکمه بسم الله ---
if (basmalaPlayBtn) {
    basmalaPlayBtn.addEventListener('click', function() {
        const audioSrc = this.dataset.src;
        const audioTitle = this.dataset.title;

        // اگر صوت دیگری در حال پخش است، آن را متوقف کن
        if (currentTrackIndex > -1) {
            playlist[currentTrackIndex].element.classList.remove('playing');
            playlist[currentTrackIndex].button.classList.remove('is-playing');
        }
        currentTrackIndex = -1; // چون این صوت جزو پلی‌لیست نیست

        mainAudio.src = audioSrc;
        nowPlayingTitle.textContent = audioTitle;
        mainAudio.play();
    });
}
});
// آکولاد اضافی در انتهای فایل که باعث خطا می‌شد، در این نسخه حذف شده است.