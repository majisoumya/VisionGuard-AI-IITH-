import React, { useRef, useState } from 'react';
import { UploadCloud, Sparkles } from 'lucide-react';

interface DropzoneProps {
  onFileSelect: (files: File[]) => void;
  multiple?: boolean;
  maxFiles?: number;
  acceptedFormats?: string[];
  disabled?: boolean;
}

export const Dropzone: React.FC<DropzoneProps> = ({
  onFileSelect,
  multiple = false,
  maxFiles = 20,
  acceptedFormats = ['.jpg', '.jpeg', '.png', '.webp'],
  disabled = false,
}) => {
  const [isDragOver, setIsDragOver] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    if (!disabled) setIsDragOver(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
    if (disabled) return;

    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      const selected = Array.from(e.dataTransfer.files);
      const filtered = selected.filter(file => {
        const ext = `.${file.name.split('.').pop()?.toLowerCase()}`;
        return acceptedFormats.includes(ext) || file.type.startsWith('image/');
      });

      if (filtered.length > 0) {
        onFileSelect(multiple ? filtered.slice(0, maxFiles) : [filtered[0]]);
      }
    }
  };

  const handleFileInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      const selected = Array.from(e.target.files);
      onFileSelect(multiple ? selected.slice(0, maxFiles) : [selected[0]]);
    }
  };

  return (
    <div
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
      onClick={() => !disabled && fileInputRef.current?.click()}
      className={`relative overflow-hidden group cursor-pointer rounded-2xl border-2 border-dashed p-8 text-center transition-all duration-500 ${
        isDragOver
          ? 'border-teal-400 bg-teal-500/15 scale-[1.02] glow-teal'
          : 'border-slate-300 dark:border-slate-700/80 bg-white/50 dark:bg-slate-900/60 hover:border-teal-500/60 dark:hover:border-teal-400/60 hover:bg-slate-50/80 dark:hover:bg-slate-800/50 hover:shadow-lg'
      } ${disabled ? 'opacity-50 cursor-not-allowed' : ''}`}
    >
      {/* Animated Laser Scanning Line on Drag Hover */}
      {isDragOver && <div className="laser-scanner" />}

      <input
        type="file"
        ref={fileInputRef}
        onChange={handleFileInputChange}
        multiple={multiple}
        accept={acceptedFormats.join(',')}
        className="hidden"
        disabled={disabled}
      />

      <div className="flex flex-col items-center justify-center relative z-10">
        <div className="w-16 h-16 rounded-2xl bg-gradient-to-tr from-teal-500/20 via-cyan-500/15 to-emerald-500/20 text-teal-600 dark:text-teal-400 flex items-center justify-center mb-4 group-hover:scale-110 group-hover:rotate-3 transition-all duration-300 shadow-inner border border-teal-500/20">
          <UploadCloud className="w-8 h-8" />
        </div>

        <h3 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-1.5">
          <span>{multiple ? 'Drop batch images here or browse' : 'Drop your image here or browse'}</span>
          <Sparkles className="w-4 h-4 text-teal-500 opacity-0 group-hover:opacity-100 transition-opacity" />
        </h3>

        <p className="text-xs text-slate-500 dark:text-slate-400 mt-1.5 max-w-sm">
          Supports <span className="font-semibold text-slate-700 dark:text-slate-300">JPEG, PNG, WEBP</span> up to 25MB {multiple ? `(Max ${maxFiles} images)` : ''}
        </p>

        <div className="mt-4 px-4 py-1.5 rounded-full text-xs font-semibold bg-teal-500/10 text-teal-700 dark:text-teal-300 border border-teal-500/30 group-hover:bg-teal-500 group-hover:text-white transition-all duration-300 shadow-sm">
          Click or Drag & Drop to Upload
        </div>
      </div>
    </div>
  );
};
