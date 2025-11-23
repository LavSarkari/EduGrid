"use client";

import { useState, useEffect, useRef } from "react";
import { subjectsAPI } from "@/lib/api";

interface SubjectAutocompleteProps {
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
  className?: string;
  onSubjectsChange?: (subjects: string[]) => void;
  multiple?: boolean;
}

export default function SubjectAutocomplete({
  value,
  onChange,
  placeholder = "Type to search subjects...",
  className = "",
  onSubjectsChange,
  multiple = false,
}: SubjectAutocompleteProps) {
  const [query, setQuery] = useState(value);
  const [suggestions, setSuggestions] = useState<any[]>([]);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [loading, setLoading] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setQuery(value);
  }, [value]);

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (
        containerRef.current &&
        !containerRef.current.contains(event.target as Node)
      ) {
        setShowSuggestions(false);
      }
    };

    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const searchSubjects = async (searchQuery: string) => {
    if (!searchQuery.trim()) {
      setSuggestions([]);
      return;
    }

    setLoading(true);
    try {
      const results = await subjectsAPI.search(searchQuery);
      setSuggestions(results || []);
      setShowSuggestions(true);
    } catch (err) {
      console.error("Failed to search subjects:", err);
      setSuggestions([]);
    } finally {
      setLoading(false);
    }
  };

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const newValue = e.target.value;
    setQuery(newValue);
    onChange(newValue);
    searchSubjects(newValue);
  };

  const handleSelectSuggestion = (subject: any) => {
    const subjectName = subject.name || subject;
    setQuery(subjectName);
    onChange(subjectName);
    setShowSuggestions(false);
    
    if (multiple && onSubjectsChange) {
      // For multiple mode, add to list
      const currentSubjects = value ? value.split(',').map(s => s.trim()) : [];
      if (!currentSubjects.includes(subjectName)) {
        onSubjectsChange([...currentSubjects, subjectName]);
      }
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "ArrowDown") {
      e.preventDefault();
      // Focus first suggestion
    } else if (e.key === "Escape") {
      setShowSuggestions(false);
    }
  };

  return (
    <div ref={containerRef} className="relative w-full">
      <input
        ref={inputRef}
        type="text"
        className={`input w-full ${className}`}
        value={query}
        onChange={handleInputChange}
        onFocus={() => {
          if (query.trim()) {
            searchSubjects(query);
          }
        }}
        onKeyDown={handleKeyDown}
        placeholder={placeholder}
      />
      {showSuggestions && suggestions.length > 0 && (
        <div className="absolute z-50 w-full mt-1 bg-white border border-border rounded-lg shadow-lg max-h-60 overflow-y-auto">
          {loading && (
            <div className="p-2 text-sm text-muted">Searching...</div>
          )}
          {suggestions.map((subject, index) => (
            <div
              key={subject.id || index}
              className="p-2 hover:bg-gray-100 cursor-pointer border-b border-border last:border-b-0"
              onClick={() => handleSelectSuggestion(subject)}
            >
              <div className="font-medium text-sm">{subject.name}</div>
              {subject.code && (
                <div className="text-xs text-muted">Code: {subject.code}</div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

