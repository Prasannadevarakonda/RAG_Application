/* ═══════════════════════════════════════════════════════════════════════════
   ENHANCED STYLES FOR RAG TEST GENERATOR
   Modern, beautiful CSS-in-JS styles with gradients, shadows, and effects
═══════════════════════════════════════════════════════════════════════════ */

export const modernStyles = {
  // Main App Container with Gradient Background
  appContainer: {
    minHeight: '100vh',
    background: 'linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)',
    fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif'
  },

  // Enhanced Sidebar
  sidebar: {
    width: '280px',
    background: 'linear-gradient(180deg, #1e3a8a 0%, #1e40af 100%)',
    boxShadow: '4px 0 24px rgba(0, 0, 0, 0.12)',
    display: 'flex',
    flexDirection: 'column',
    transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)'
  },

  // Glassmorphism Card
  glassCard: {
    background: 'rgba(255, 255, 255, 0.9)',
    backdropFilter: 'blur(10px)',
    border: '1px solid rgba(255, 255, 255, 0.3)',
    borderRadius: '16px',
    boxShadow: '0 8px 32px rgba(31, 38, 135, 0.15)',
    padding: '24px',
    transition: 'all 0.3s ease'
  },

  // Animated Button - Primary
  buttonPrimary: {
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    color: '#ffffff',
    border: 'none',
    borderRadius: '12px',
    padding: '14px 28px',
    fontSize: '15px',
    fontWeight: 600,
    cursor: 'pointer',
    boxShadow: '0 4px 15px rgba(102, 126, 234, 0.4)',
    transition: 'all 0.3s ease',
    position: 'relative',
    overflow: 'hidden'
  },

  // Animated Button - Secondary
  buttonSecondary: {
    background: '#ffffff',
    color: '#667eea',
    border: '2px solid #667eea',
    borderRadius: '12px',
    padding: '12px 24px',
    fontSize: '14px',
    fontWeight: 600,
    cursor: 'pointer',
    transition: 'all 0.3s ease'
  },

  // Enhanced Input Field
  inputField: {
    width: '100%',
    padding: '14px 18px',
    border: '2px solid #e5e7eb',
    borderRadius: '12px',
    fontSize: '15px',
    background: '#ffffff',
    transition: 'all 0.3s ease',
    outline: 'none'
  },

  // Modern Card with Hover Effect
  modernCard: {
    background: '#ffffff',
    borderRadius: '16px',
    padding: '24px',
    boxShadow: '0 2px 8px rgba(0, 0, 0, 0.08)',
    transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
    cursor: 'pointer',
    border: '1px solid #f3f4f6'
  },

  // Gradient Text
  gradientText: {
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    WebkitBackgroundClip: 'text',
    WebkitTextFillColor: 'transparent',
    backgroundClip: 'text',
    fontWeight: 700
  },

  // Status Badge
  statusBadge: (status) => ({
    padding: '6px 14px',
    borderRadius: '999px',
    fontSize: '12px',
    fontWeight: 600,
    display: 'inline-block',
    ...(status === 'success' && {
      background: 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
      color: '#ffffff'
    }),
    ...(status === 'error' && {
      background: 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)',
      color: '#ffffff'
    }),
    ...(status === 'warning' && {
      background: 'linear-gradient(135deg, #f59e0b 0%, #d97706 100%)',
      color: '#ffffff'
    }),
    ...(status === 'info' && {
      background: 'linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)',
      color: '#ffffff'
    })
  }),

  // Loading Spinner Container
  spinnerContainer: {
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    justifyContent: 'center',
    padding: '48px',
    gap: '16px'
  },

  // Progress Bar Container
  progressBarContainer: {
    width: '100%',
    height: '8px',
    background: '#e5e7eb',
    borderRadius: '4px',
    overflow: 'hidden',
    position: 'relative'
  },

  progressBarFill: (progress) => ({
    height: '100%',
    width: `${progress}%`,
    background: 'linear-gradient(90deg, #667eea 0%, #764ba2 100%)',
    transition: 'width 0.5s ease',
    borderRadius: '4px'
  }),

  // Section Header
  sectionHeader: {
    fontSize: '24px',
    fontWeight: 700,
    color: '#111827',
    marginBottom: '16px',
    display: 'flex',
    alignItems: 'center',
    gap: '12px'
  },

  // Tooltip
  tooltip: {
    position: 'absolute',
    background: 'rgba(17, 24, 39, 0.95)',
    color: '#ffffff',
    padding: '8px 12px',
    borderRadius: '8px',
    fontSize: '13px',
    fontWeight: 500,
    whiteSpace: 'nowrap',
    zIndex: 1000,
    boxShadow: '0 4px 12px rgba(0, 0, 0, 0.2)'
  },

  // Floating Card
  floatingCard: {
    position: 'relative',
    background: '#ffffff',
    borderRadius: '20px',
    padding: '32px',
    boxShadow: '0 10px 40px rgba(0, 0, 0, 0.12)',
    transition: 'all 0.4s cubic-bezier(0.4, 0, 0.2, 1)'
  },

  // Icon Container with Gradient
  iconContainer: {
    width: '48px',
    height: '48px',
    borderRadius: '12px',
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    color: '#ffffff',
    boxShadow: '0 4px 12px rgba(102, 126, 234, 0.3)'
  },

  // Divider with Gradient
  gradientDivider: {
    height: '1px',
    background: 'linear-gradient(90deg, transparent 0%, #e5e7eb 50%, transparent 100%)',
    margin: '24px 0'
  },

  // Tab Button
  tabButton: (isActive) => ({
    padding: '12px 24px',
    border: 'none',
    background: isActive 
      ? 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
      : 'transparent',
    color: isActive ? '#ffffff' : '#6b7280',
    fontWeight: isActive ? 700 : 500,
    fontSize: '14px',
    borderRadius: '12px',
    cursor: 'pointer',
    transition: 'all 0.3s ease',
    position: 'relative'
  }),

  // Stat Card
  statCard: {
    background: 'linear-gradient(135deg, #ffffff 0%, #f9fafb 100%)',
    borderRadius: '16px',
    padding: '24px',
    border: '1px solid #e5e7eb',
    transition: 'all 0.3s ease'
  },

  // Success Message
  successMessage: {
    padding: '16px 20px',
    background: 'linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%)',
    border: '1px solid #6ee7b7',
    borderRadius: '12px',
    color: '#065f46',
    fontSize: '14px',
    fontWeight: 500,
    display: 'flex',
    alignItems: 'center',
    gap: '12px'
  },

  // Error Message
  errorMessage: {
    padding: '16px 20px',
    background: 'linear-gradient(135deg, #fee2e2 0%, #fecaca 100%)',
    border: '1px solid #fca5a5',
    borderRadius: '12px',
    color: '#991b1b',
    fontSize: '14px',
    fontWeight: 500,
    display: 'flex',
    alignItems: 'center',
    gap: '12px'
  },

  // Skeleton Loader
  skeleton: {
    background: 'linear-gradient(90deg, #f3f4f6 0%, #e5e7eb 50%, #f3f4f6 100%)',
    backgroundSize: '200% 100%',
    animation: 'shimmer 1.5s infinite',
    borderRadius: '8px'
  }
};

// CSS Keyframes for animations (add to global styles or CSS file)
export const globalAnimations = `
  @keyframes shimmer {
    0% { background-position: -200% 0; }
    100% { background-position: 200% 0; }
  }

  @keyframes fadeIn {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
  }

  @keyframes slideIn {
    from { transform: translateX(-20px); opacity: 0; }
    to { transform: translateX(0); opacity: 1; }
  }

  @keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
  }

  @keyframes bounce {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-10px); }
  }

  /* Button hover ripple effect */
  .ripple {
    position: relative;
    overflow: hidden;
  }

  .ripple:after {
    content: "";
    position: absolute;
    top: 50%;
    left: 50%;
    width: 5px;
    height: 5px;
    background: rgba(255, 255, 255, 0.5);
    opacity: 0;
    border-radius: 100%;
    transform: scale(1, 1) translate(-50%);
    transform-origin: 50% 50%;
  }

  .ripple:focus:not(:active)::after {
    animation: ripple 1s ease-out;
  }

  @keyframes ripple {
    0% {
      transform: scale(0, 0);
      opacity: 1;
    }
    20% {
      transform: scale(25, 25);
      opacity: 1;
    }
    100% {
      opacity: 0;
      transform: scale(40, 40);
    }
  }

  /* Card hover effects */
  .hover-lift:hover {
    transform: translateY(-8px);
    box-shadow: 0 12px 24px rgba(0, 0, 0, 0.15);
  }

  .hover-glow:hover {
    box-shadow: 0 0 20px rgba(102, 126, 234, 0.5);
  }

  /* Smooth transitions */
  * {
    transition: all 0.3s ease;
  }

  /* Scrollbar styling */
  ::-webkit-scrollbar {
    width: 8px;
    height: 8px;
  }

  ::-webkit-scrollbar-track {
    background: #f1f5f9;
    border-radius: 10px;
  }

  ::-webkit-scrollbar-thumb {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-radius: 10px;
  }

  ::-webkit-scrollbar-thumb:hover {
    background: linear-gradient(135deg, #5568d3 0%, #63398e 100%);
  }
`;

export default modernStyles;
