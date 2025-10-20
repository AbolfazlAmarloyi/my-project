import React, { useState, useEffect } from 'react';

function SortModal({ isOpen, onClose, onApplySort, currentOrdering }) {
  const [option, setOption] = useState('number');
  const [direction, setDirection] = useState('asc');

  useEffect(() => {
    if (isOpen && typeof currentOrdering === 'string') {
      if (currentOrdering.startsWith('-')) {
        setDirection('desc');
        setOption(currentOrdering.substring(1));
      } else {
        setDirection('asc');
        setOption(currentOrdering);
      }
    }
  }, [isOpen, currentOrdering]);

  if (!isOpen) {
    return null;
  }

  const handleApply = () => {
    const finalOrdering = direction === 'desc' ? `-${option}` : option;
    onApplySort(finalOrdering);
    onClose();
  };

  return (
    <div className="modal-overlay show" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>مرتب‌سازی بر اساس</h2>
          <button className="modal-close-btn" onClick={onClose}>&times;</button>
        </div>
        <div className="modal-body">
          <div className="sort-options">
            <label><input type="radio" name="sort_by" value="number" checked={option === 'number'} onChange={(e) => setOption(e.target.value)} /> بر اساس شماره سوره</label>
            <label><input type="radio" name="sort_by" value="name" checked={option === 'name'} onChange={(e) => setOption(e.target.value)} /> بر اساس نام سوره</label>
            <label><input type="radio" name="sort_by" value="revelation_order" checked={option === 'revelation_order'} onChange={(e) => setOption(e.target.value)} /> بر اساس ترتیب نزول</label>
          </div>
          <div className="sort-direction">
            <button onClick={() => setDirection('asc')} className={direction === 'asc' ? 'active' : ''}><i className="bi bi-arrow-down"></i> صعودی</button>
            <button onClick={() => setDirection('desc')} className={direction === 'desc' ? 'active' : ''}><i className="bi bi-arrow-up"></i> نزولی</button>
          </div>
        </div>
        <div className="modal-footer">
          <button className="modal-btn confirm-btn" onClick={handleApply}>اعمال</button>
        </div>
      </div>
    </div>
  );
}

export default SortModal;