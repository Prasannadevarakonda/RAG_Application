import { motion, AnimatePresence } from 'framer-motion';

/* ═══════════════════════════════════════════════════════════════════════════
   ENHANCED UI COMPONENTS WITH MODERN ANIMATIONS & EFFECTS
   Beautiful, realistic UI improvements for RAG Test Generator
═══════════════════════════════════════════════════════════════════════════ */

// Animation variants for smooth page transitions
export const pageVariants = {
  initial: { opacity: 0, x: -20 },
  animate: { opacity: 1, x: 0 },
  exit: { opacity: 0, x: 20 }
};

export const pageTransition = {
  type: "tween",
  ease: "anticipate",
  duration: 0.4
};

// Card animation with hover effects
export const cardVariants = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0 },
  hover: { 
    y: -5, 
    boxShadow: "0 20px 40px rgba(37, 99, 235, 0.15)",
    transition: { duration: 0.2 }
  }
};

// Button animation
export const buttonVariants = {
  hover: { scale: 1.05, transition: { duration: 0.2 } },
  tap: { scale: 0.95 }
};

// Staggered list animation
export const listContainerVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: 0.1
    }
  }
};

export const listItemVariants = {
  hidden: { opacity: 0, x: -20 },
  visible: { opacity: 1, x: 0 }
};

/* ═══════════════════════════════════════════════════════════════════════════
   GLASSMORPHISM STYLES
═══════════════════════════════════════════════════════════════════════════ */

export const glassCard = {
  background: 'rgba(255, 255, 255, 0.85)',
  backdropFilter: 'blur(10px)',
  border: '1px solid rgba(255, 255, 255, 0.3)',
  boxShadow: '0 8px 32px rgba(0, 0, 0, 0.1)',
  borderRadius: '16px'
};

export const glassCardDark = {
  background: 'rgba(30, 41, 59, 0.7)',
  backdropFilter: 'blur(16px)',
  border: '1px solid rgba(148, 163, 184, 0.2)',
  boxShadow: '0 8px 32px rgba(0, 0, 0, 0.3)',
  borderRadius: '16px'
};

/* ═══════════════════════════════════════════════════════════════════════════
   ENHANCED COMPONENTS
═══════════════════════════════════════════════════════════════════════════ */

// Animated Card Component
export const AnimatedCard = ({ children, delay = 0, ...props }) => (
  <motion.div
    variants={cardVariants}
    initial="initial"
    animate="animate"
    whileHover="hover"
    transition={{ delay }}
    {...props}
  >
    {children}
  </motion.div>
);

// Animated Button Component
export const AnimatedButton = ({ children, onClick, style, disabled, ...props }) => (
  <motion.button
    variants={buttonVariants}
    whileHover={!disabled ? "hover" : {}}
    whileTap={!disabled ? "tap" : {}}
    onClick={onClick}
    disabled={disabled}
    style={{
      ...style,
      position: 'relative',
      overflow: 'hidden'
    }}
    {...props}
  >
    {children}
  </motion.button>
);

// Loading Skeleton
export const Skeleton = ({ width = '100%', height = '20px', style = {} }) => (
  <motion.div
    animate={{
      opacity: [0.5, 1, 0.5]
    }}
    transition={{
      duration: 1.5,
      repeat: Infinity,
      ease: "easeInOut"
    }}
    style={{
      width,
      height,
      background: 'linear-gradient(90deg, #f3f4f6 0%, #e5e7eb 50%, #f3f4f6 100%)',
      borderRadius: '8px',
      ...style
    }}
  />
);

// Pulse Loader
export const PulseLoader = () => (
  <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
    {[0, 1, 2].map((i) => (
      <motion.div
        key={i}
        animate={{
          scale: [1, 1.3, 1],
          opacity: [0.5, 1, 0.5]
        }}
        transition={{
          duration: 1,
          repeat: Infinity,
          delay: i * 0.2
        }}
        style={{
          width: '10px',
          height: '10px',
          borderRadius: '50%',
          background: '#2563EB'
        }}
      />
    ))}
  </div>
);

// Gradient Background
export const GradientBackground = ({ children, style = {} }) => (
  <div
    style={{
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      minHeight: '100vh',
      ...style
    }}
  >
    {children}
  </div>
);

// Animated Page Wrapper
export const AnimatedPage = ({ children }) => (
  <motion.div
    variants={pageVariants}
    initial="initial"
    animate="animate"
    exit="exit"
    transition={pageTransition}
    style={{ width: '100%', height: '100%' }}
  >
    {children}
  </motion.div>
);

// Enhanced Tab Navigation
export const TabNavigation = ({ tabs, activeTab, onTabClick }) => (
  <div style={{ display: 'flex', gap: '8px', borderBottom: '2px solid #E5E7EB', paddingBottom: '2px' }}>
    {tabs.map((tab) => {
      const isActive = activeTab === tab.id;
      return (
        <motion.button
          key={tab.id}
          onClick={() => onTabClick(tab.id)}
          whileHover={{ y: -2 }}
          whileTap={{ y: 0 }}
          style={{
            padding: '12px 24px',
            border: 'none',
            background: isActive ? 'linear-gradient(135deg, #2563EB 0%, #1E40AF 100%)' : 'transparent',
            color: isActive ? '#ffffff' : '#6B7280',
            fontWeight: isActive ? 700 : 500,
            fontSize: '14px',
            borderRadius: '8px 8px 0 0',
            cursor: 'pointer',
            transition: 'all 0.2s',
            position: 'relative'
          }}
        >
          {tab.label}
          {isActive && (
            <motion.div
              layoutId="activeTab"
              style={{
                position: 'absolute',
                bottom: '-2px',
                left: 0,
                right: 0,
                height: '2px',
                background: '#2563EB'
              }}
            />
          )}
        </motion.button>
      );
    })}
  </div>
);

// Enhanced Card with Gradient Border
export const GradientBorderCard = ({ children, style = {}, ...props }) => (
  <motion.div
    whileHover={{ scale: 1.02 }}
    transition={{ duration: 0.2 }}
    style={{
      position: 'relative',
      padding: '1px',
      background: 'linear-gradient(135deg, #667eea, #764ba2)',
      borderRadius: '16px',
      ...style
    }}
    {...props}
  >
    <div style={{
      background: '#ffffff',
      borderRadius: '15px',
      padding: '24px',
      height: '100%'
    }}>
      {children}
    </div>
  </motion.div>
);

// Floating Action Button
export const FloatingActionButton = ({ onClick, icon, label }) => (
  <motion.button
    onClick={onClick}
    whileHover={{ scale: 1.1, boxShadow: '0 12px 40px rgba(37, 99, 235, 0.4)' }}
    whileTap={{ scale: 0.9 }}
    style={{
      position: 'fixed',
      bottom: '32px',
      right: '32px',
      width: '64px',
      height: '64px',
      borderRadius: '50%',
      background: 'linear-gradient(135deg, #2563EB 0%, #1E40AF 100%)',
      color: '#ffffff',
      border: 'none',
      cursor: 'pointer',
      boxShadow: '0 8px 24px rgba(37, 99, 235, 0.3)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      zIndex: 1000
    }}
    title={label}
  >
    {icon}
  </motion.button>
);

// Progress Bar
export const ProgressBar = ({ progress, color = '#2563EB' }) => (
  <div style={{ width: '100%', height: '8px', background: '#E5E7EB', borderRadius: '4px', overflow: 'hidden' }}>
    <motion.div
      initial={{ width: 0 }}
      animate={{ width: `${progress}%` }}
      transition={{ duration: 0.5, ease: "easeOut" }}
      style={{
        height: '100%',
        background: `linear-gradient(90deg, ${color} 0%, ${color}dd 100%)`,
        borderRadius: '4px'
      }}
    />
  </div>
);

// Toast Notification
export const Toast = ({ message, type = 'success', onClose }) => {
  const bgColor = {
    success: 'linear-gradient(135deg, #10B981 0%, #059669 100%)',
    error: 'linear-gradient(135deg, #EF4444 0%, #DC2626 100%)',
    warning: 'linear-gradient(135deg, #F59E0B 0%, #D97706 100%)',
    info: 'linear-gradient(135deg, #3B82F6 0%, #2563EB 100%)'
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 50, scale: 0.3 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      exit={{ opacity: 0, scale: 0.5, transition: { duration: 0.2 } }}
      style={{
        position: 'fixed',
        bottom: '24px',
        right: '24px',
        padding: '16px 24px',
        background: bgColor[type],
        color: '#ffffff',
        borderRadius: '12px',
        boxShadow: '0 8px 24px rgba(0, 0, 0, 0.2)',
        display: 'flex',
        alignItems: 'center',
        gap: '12px',
        zIndex: 9999,
        minWidth: '300px'
      }}
    >
      <span style={{ flex: 1, fontWeight: 500 }}>{message}</span>
      <button
        onClick={onClose}
        style={{
          background: 'rgba(255, 255, 255, 0.2)',
          border: 'none',
          color: '#ffffff',
          width: '24px',
          height: '24px',
          borderRadius: '50%',
          cursor: 'pointer',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center'
        }}
      >
        ×
      </button>
    </motion.div>
  );
};

// Modal with Backdrop
export const Modal = ({ isOpen, onClose, children, title }) => (
  <AnimatePresence>
    {isOpen && (
      <>
        {/* Backdrop */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          onClick={onClose}
          style={{
            position: 'fixed',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            background: 'rgba(0, 0, 0, 0.5)',
            backdropFilter: 'blur(4px)',
            zIndex: 9998
          }}
        />
        
        {/* Modal Content */}
        <motion.div
          initial={{ opacity: 0, scale: 0.9, y: 20 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          exit={{ opacity: 0, scale: 0.9, y: 20 }}
          style={{
            position: 'fixed',
            top: '50%',
            left: '50%',
            transform: 'translate(-50%, -50%)',
            background: '#ffffff',
            borderRadius: '16px',
            boxShadow: '0 24px 48px rgba(0, 0, 0, 0.2)',
            maxWidth: '600px',
            width: '90%',
            maxHeight: '80vh',
            overflow: 'auto',
            zIndex: 9999
          }}
        >
          {title && (
            <div style={{
              padding: '24px',
              borderBottom: '1px solid #E5E7EB',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center'
            }}>
              <h2 style={{ margin: 0, fontSize: '20px', fontWeight: 700, color: '#111827' }}>{title}</h2>
              <button
                onClick={onClose}
                style={{
                  background: 'none',
                  border: 'none',
                  fontSize: '24px',
                  color: '#9CA3AF',
                  cursor: 'pointer',
                  padding: '4px 8px'
                }}
              >
                ×
              </button>
            </div>
          )}
          <div style={{ padding: '24px' }}>
            {children}
          </div>
        </motion.div>
      </>
    )}
  </AnimatePresence>
);

// Shimmer Effect for Loading Cards
export const ShimmerCard = () => (
  <div style={{ padding: '24px', background: '#ffffff', borderRadius: '12px', border: '1px solid #E5E7EB' }}>
    <Skeleton width="60%" height="24px" style={{ marginBottom: '16px' }} />
    <Skeleton width="100%" height="16px" style={{ marginBottom: '8px' }} />
    <Skeleton width="100%" height="16px" style={{ marginBottom: '8px' }} />
    <Skeleton width="80%" height="16px" />
  </div>
);

// Badge Component
export const Badge = ({ children, color = '#2563EB', style = {} }) => (
  <motion.span
    initial={{ scale: 0 }}
    animate={{ scale: 1 }}
    style={{
      display: 'inline-block',
      padding: '4px 12px',
      background: `${color}15`,
      color: color,
      borderRadius: '999px',
      fontSize: '12px',
      fontWeight: 600,
      ...style
    }}
  >
    {children}
  </motion.span>
);

// Animated Counter
export const AnimatedCounter = ({ value, duration = 1 }) => {
  const [count, setCount] = React.useState(0);

  React.useEffect(() => {
    let startTime;
    let animationFrame;

    const animate = (timestamp) => {
      if (!startTime) startTime = timestamp;
      const progress = (timestamp - startTime) / (duration * 1000);

      if (progress < 1) {
        setCount(Math.floor(value * progress));
        animationFrame = requestAnimationFrame(animate);
      } else {
        setCount(value);
      }
    };

    animationFrame = requestAnimationFrame(animate);

    return () => cancelAnimationFrame(animationFrame);
  }, [value, duration]);

  return <span>{count}</span>;
};

export default {
  AnimatedCard,
  AnimatedButton,
  AnimatedPage,
  Skeleton,
  PulseLoader,
  GradientBackground,
  TabNavigation,
  GradientBorderCard,
  FloatingActionButton,
  ProgressBar,
  Toast,
  Modal,
  ShimmerCard,
  Badge,
  AnimatedCounter,
  pageVariants,
  pageTransition,
  cardVariants,
  buttonVariants,
  glassCard,
  glassCardDark
};
