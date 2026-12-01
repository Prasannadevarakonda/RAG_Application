import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  AnimatedCard,
  AnimatedButton,
  AnimatedPage,
  GradientBorderCard,
  PulseLoader,
  ProgressBar,
  Badge,
  Toast,
  Modal,
  ShimmerCard,
  TabNavigation,
  pageVariants,
  pageTransition,
  glassCard
} from './EnhancedUI';
import modernStyles from './ModernStyles';
import './modern-ui.css';

/* ═══════════════════════════════════════════════════════════════════════════
   DEMO COMPONENT - Showcase of Enhanced UI Components
   This demonstrates all the beautiful animations and effects
═══════════════════════════════════════════════════════════════════════════ */

const UIDemo = () => {
  const [activeTab, setActiveTab] = useState('components');
  const [showToast, setShowToast] = useState(false);
  const [showModal, setShowModal] = useState(false);
  const [progress, setProgress] = useState(60);

  const tabs = [
    { id: 'components', label: 'Components' },
    { id: 'animations', label: 'Animations' },
    { id: 'effects', label: 'Effects' }
  ];

  return (
    <div style={{
      minHeight: '100vh',
      background: 'linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)',
      padding: '40px 20px'
    }}>
      <div style={{ maxWidth: '1200px', margin: '0 auto' }}>
        
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          style={{ textAlign: 'center', marginBottom: '48px' }}
        >
          <h1 style={{
            ...modernStyles.gradientText,
            fontSize: '48px',
            marginBottom: '16px'
          }}>
            RAG Test Generator
          </h1>
          <p style={{ fontSize: '18px', color: '#6b7280' }}>
            Modern, Beautiful UI with Smooth Animations
          </p>
        </motion.div>

        {/* Tab Navigation */}
        <TabNavigation
          tabs={tabs}
          activeTab={activeTab}
          onTabClick={setActiveTab}
        />

        {/* Content */}
        <AnimatePresence mode="wait">
          <motion.div
            key={activeTab}
            variants={pageVariants}
            initial="initial"
            animate="animate"
            exit="exit"
            transition={pageTransition}
            style={{ marginTop: '32px' }}
          >
            {activeTab === 'components' && (
              <div style={{ display: 'grid', gap: '24px', gridTemplateColumns: 'repeat(auto-fit, minmax(350px, 1fr))' }}>
                
                {/* Animated Cards */}
                <AnimatedCard delay={0.1} style={{ ...modernStyles.glassCard }}>
                  <h3 style={{ marginTop: 0, color: '#111827' }}>Animated Cards</h3>
                  <p style={{ color: '#6b7280', lineHeight: 1.6 }}>
                    Beautiful cards with smooth entrance animations and hover effects.
                    Hover over this card to see it lift up!
                  </p>
                  <Badge color="#10b981">New</Badge>
                </AnimatedCard>

                <AnimatedCard delay={0.2} style={{ ...modernStyles.glassCard }}>
                  <h3 style={{ marginTop: 0, color: '#111827' }}>Gradient Borders</h3>
                  <GradientBorderCard style={{ padding: '16px', marginTop: '16px' }}>
                    <p style={{ margin: 0, color: '#6b7280' }}>
                      Cards with beautiful gradient borders
                    </p>
                  </GradientBorderCard>
                </AnimatedCard>

                <AnimatedCard delay={0.3} style={{ ...modernStyles.glassCard }}>
                  <h3 style={{ marginTop: 0, color: '#111827' }}>Loading States</h3>
                  <div style={{ marginTop: '16px' }}>
                    <PulseLoader />
                  </div>
                  <div style={{ marginTop: '24px' }}>
                    <p style={{ fontSize: '14px', color: '#6b7280', marginBottom: '8px' }}>
                      Progress: {progress}%
                    </p>
                    <ProgressBar progress={progress} />
                    <div style={{ marginTop: '12px', display: 'flex', gap: '8px' }}>
                      <button
                        onClick={() => setProgress(Math.max(0, progress - 10))}
                        style={{ ...modernStyles.buttonSecondary, padding: '8px 16px', fontSize: '12px' }}
                      >
                        -10%
                      </button>
                      <button
                        onClick={() => setProgress(Math.min(100, progress + 10))}
                        style={{ ...modernStyles.buttonSecondary, padding: '8px 16px', fontSize: '12px' }}
                      >
                        +10%
                      </button>
                    </div>
                  </div>
                </AnimatedCard>

                <AnimatedCard delay={0.4} style={{ ...modernStyles.glassCard }}>
                  <h3 style={{ marginTop: 0, color: '#111827' }}>Buttons & Interactions</h3>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', marginTop: '16px' }}>
                    <AnimatedButton style={{ ...modernStyles.buttonPrimary }}>
                      Primary Button
                    </AnimatedButton>
                    <AnimatedButton style={{ ...modernStyles.buttonSecondary }}>
                      Secondary Button
                    </AnimatedButton>
                    <AnimatedButton
                      onClick={() => setShowToast(true)}
                      style={{ ...modernStyles.buttonPrimary, background: modernStyles.statusBadge('success').background }}
                    >
                      Show Toast
                    </AnimatedButton>
                    <AnimatedButton
                      onClick={() => setShowModal(true)}
                      style={{ ...modernStyles.buttonPrimary, background: modernStyles.statusBadge('info').background }}
                    >
                      Open Modal
                    </AnimatedButton>
                  </div>
                </AnimatedCard>

                <AnimatedCard delay={0.5} style={{ ...modernStyles.glassCard }}>
                  <h3 style={{ marginTop: 0, color: '#111827' }}>Status Badges</h3>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', marginTop: '16px' }}>
                    <Badge color="#10b981">Success</Badge>
                    <Badge color="#ef4444">Error</Badge>
                    <Badge color="#f59e0b">Warning</Badge>
                    <Badge color="#3b82f6">Info</Badge>
                    <Badge color="#8b5cf6">Custom</Badge>
                  </div>
                </AnimatedCard>

                <AnimatedCard delay={0.6} style={{ ...modernStyles.glassCard }}>
                  <h3 style={{ marginTop: 0, color: '#111827' }}>Loading Skeleton</h3>
                  <ShimmerCard />
                </AnimatedCard>
              </div>
            )}

            {activeTab === 'animations' && (
              <div style={{ display: 'grid', gap: '24px' }}>
                <AnimatedCard style={{ ...modernStyles.glassCard }}>
                  <h2 className="text-gradient" style={{ marginTop: 0 }}>Smooth Page Transitions</h2>
                  <p style={{ color: '#6b7280', lineHeight: 1.6 }}>
                    Every page change includes smooth fade and slide animations.
                    Switch between tabs to see the effect!
                  </p>
                </AnimatedCard>

                <div style={{ display: 'grid', gap: '16px', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))' }}>
                  {[1, 2, 3, 4, 5, 6].map((item, index) => (
                    <motion.div
                      key={item}
                      initial={{ opacity: 0, scale: 0.8 }}
                      animate={{ opacity: 1, scale: 1 }}
                      transition={{ delay: index * 0.1 }}
                      className="card-hover"
                      style={{
                        ...modernStyles.modernCard,
                        padding: '24px',
                        textAlign: 'center'
                      }}
                    >
                      <div style={{
                        ...modernStyles.iconContainer,
                        margin: '0 auto 16px'
                      }}>
                        <span style={{ fontSize: '24px' }}>🚀</span>
                      </div>
                      <h4 style={{ margin: '0 0 8px', color: '#111827' }}>Item {item}</h4>
                      <p style={{ margin: 0, fontSize: '14px', color: '#6b7280' }}>
                        Staggered animation
                      </p>
                    </motion.div>
                  ))}
                </div>
              </div>
            )}

            {activeTab === 'effects' && (
              <div style={{ display: 'grid', gap: '24px' }}>
                <AnimatedCard style={{ ...modernStyles.glassCard }}>
                  <h2 className="text-gradient" style={{ marginTop: 0 }}>Glassmorphism Effects</h2>
                  <p style={{ color: '#6b7280', lineHeight: 1.6 }}>
                    Modern frosted glass effect with backdrop blur for a premium look.
                  </p>
                </AnimatedCard>

                <div style={{ display: 'grid', gap: '24px', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))' }}>
                  <div className="card-hover card-glow" style={{ ...modernStyles.floatingCard }}>
                    <div style={{ ...modernStyles.iconContainer, marginBottom: '16px' }}>
                      <span style={{ fontSize: '24px' }}>✨</span>
                    </div>
                    <h3 style={{ margin: '0 0 12px', color: '#111827' }}>Glow Effect</h3>
                    <p style={{ margin: 0, color: '#6b7280', fontSize: '14px' }}>
                      Hover to see the beautiful glow effect around this card.
                    </p>
                  </div>

                  <div className="card-hover" style={{ ...modernStyles.statCard }}>
                    <div style={{ fontSize: '36px', fontWeight: 700, ...modernStyles.gradientText }}>
                      2,543
                    </div>
                    <p style={{ margin: '8px 0 0', color: '#6b7280', fontSize: '14px' }}>
                      Tests Generated
                    </p>
                  </div>

                  <div className="card-hover" style={{ ...modernStyles.floatingCard, background: modernStyles.statusBadge('success').background }}>
                    <h3 style={{ margin: '0 0 12px', color: '#ffffff' }}>Success Card</h3>
                    <p style={{ margin: 0, color: 'rgba(255, 255, 255, 0.9)', fontSize: '14px' }}>
                      Beautiful gradient background with white text.
                    </p>
                  </div>
                </div>

                {/* Color Palette */}
                <AnimatedCard style={{ ...modernStyles.glassCard }}>
                  <h3 style={{ marginTop: 0, color: '#111827' }}>Modern Color Gradients</h3>
                  <div style={{ display: 'grid', gap: '12px', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))' }}>
                    <div style={{
                      height: '80px',
                      borderRadius: '12px',
                      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: '#ffffff',
                      fontWeight: 600
                    }}>
                      Primary
                    </div>
                    <div style={{
                      height: '80px',
                      borderRadius: '12px',
                      background: 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: '#ffffff',
                      fontWeight: 600
                    }}>
                      Success
                    </div>
                    <div style={{
                      height: '80px',
                      borderRadius: '12px',
                      background: 'linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: '#ffffff',
                      fontWeight: 600
                    }}>
                      Info
                    </div>
                    <div style={{
                      height: '80px',
                      borderRadius: '12px',
                      background: 'linear-gradient(135deg, #f59e0b 0%, #d97706 100%)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: '#ffffff',
                      fontWeight: 600
                    }}>
                      Warning
                    </div>
                  </div>
                </AnimatedCard>
              </div>
            )}
          </motion.div>
        </AnimatePresence>

        {/* Toast Notification */}
        <AnimatePresence>
          {showToast && (
            <Toast
              message="This is a beautiful toast notification!"
              type="success"
              onClose={() => setShowToast(false)}
            />
          )}
        </AnimatePresence>

        {/* Modal */}
        <Modal
          isOpen={showModal}
          onClose={() => setShowModal(false)}
          title="Beautiful Modal"
        >
          <p style={{ color: '#6b7280', lineHeight: 1.6 }}>
            This modal features smooth animations, a blur backdrop, and elegant styling.
            It's perfect for displaying important information or forms.
          </p>
          <div style={{ marginTop: '24px', display: 'flex', gap: '12px', justifyContent: 'flex-end' }}>
            <AnimatedButton
              onClick={() => setShowModal(false)}
              style={{ ...modernStyles.buttonSecondary }}
            >
              Cancel
            </AnimatedButton>
            <AnimatedButton
              onClick={() => setShowModal(false)}
              style={{ ...modernStyles.buttonPrimary }}
            >
              Confirm
            </AnimatedButton>
          </div>
        </Modal>
      </div>
    </div>
  );
};

export default UIDemo;
