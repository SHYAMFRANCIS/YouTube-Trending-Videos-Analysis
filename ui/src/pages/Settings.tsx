import { motion } from 'framer-motion';
import { Card } from '../components/ui';

export function Settings() {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      className="p-6 space-y-8"
    >
      <header>
        <h1 className="text-2xl font-bold text-text-primary">Settings</h1>
        <p className="text-text-secondary text-sm">Configure your analysis workspace</p>
      </header>

      <div className="max-w-2xl">
        <Card className="space-y-6">
          <div>
            <h3 className="text-lg font-semibold text-text-primary mb-2">API Configuration</h3>
            <p className="text-sm text-text-secondary mb-4">
              Manage your YouTube Data API credentials and region settings.
            </p>
            <div className="p-4 rounded-lg bg-neutral-bg3 border border-white/5 font-mono text-xs text-text-muted">
              # Edit .env to change these values
              <br />
              DEFAULT_REGION=US
              <br />
              DEFAULT_CATEGORY_ID=0
            </div>
          </div>

          <div className="pt-6 border-t border-white/5">
            <h3 className="text-lg font-semibold text-text-primary mb-2">Theme Preferences</h3>
            <p className="text-sm text-text-secondary">
              The system defaults to a high-contrast dark theme optimized for data visualization.
            </p>
          </div>
        </Card>
      </div>
    </motion.div>
  );
}
