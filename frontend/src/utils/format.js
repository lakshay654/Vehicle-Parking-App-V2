function formatDate(dateString) {
  if (!dateString) return 'N/A';
  const date = new Date(dateString);
  return date.toLocaleDateString('en-IN', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  });
}

function formatDateTime(dateString) {
  if (!dateString) return 'N/A';
  const date = new Date(dateString);
  return date.toLocaleString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    hour12: true
  });
}

function formatPrice(price) {
  return parseFloat(price || 0).toFixed(2);
}

function formatDuration(startTime, endTime = null) {
  if (!startTime) return 'N/A';
  
  // If startTime is already a duration in seconds (number), use it directly
  if (typeof startTime === 'number' || (!isNaN(Number(startTime)) && Number(startTime) > 0)) {
    const durationSeconds = Number(startTime);
    const hours = Math.floor(durationSeconds / 3600);
    const minutes = Math.floor((durationSeconds % 3600) / 60);
    return hours > 0 ? `${hours} hrs ${minutes} mins` : `${minutes} mins`;
  }
  
  // Calculate duration from timestamps
  const start = new Date(startTime);
  const end = endTime ? new Date(endTime) : new Date();
  const diffMs = end - start;
  
  if (diffMs < 0) return 'N/A';
  
  const hours = Math.floor(diffMs / (1000 * 60 * 60));
  const minutes = Math.floor((diffMs % (1000 * 60 * 60)) / (1000 * 60));
  
  if (hours > 24) {
    const days = Math.floor(hours / 24);
    const remainingHours = hours % 24;
    return `${days} days, ${remainingHours} hrs, ${minutes} mins`;
  }
  
  return hours > 0 ? `${hours} hrs ${minutes} mins` : `${minutes} mins`;
}

export {
  formatDate,
  formatDateTime,
  formatPrice,
  formatDuration
};