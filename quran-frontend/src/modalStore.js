// src/modalStore.js

import { create } from 'zustand';

const useModalStore = create((set) => ({
  isCourseModalOpen: false,
  openCourseModal: () => set({ isCourseModalOpen: true }),
  closeCourseModal: () => set({ isCourseModalOpen: false }),
}));

export default useModalStore;