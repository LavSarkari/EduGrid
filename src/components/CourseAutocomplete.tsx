"use client";

import { useState, useEffect, useRef } from "react";
import { coursesAPI } from "@/lib/api";
import { useAuth } from "@/lib/hooks/useAuth";

interface CourseAutocompleteProps {
  value: number | string | null;
  onChange: (value: number | null) => void;
  placeholder?: string;
  className?: string;
  university_id?: number;
}

export default function CourseAutocomplete({
  value,
  onChange,
  placeholder = "Type to search courses...",
  className = "",
  university_id,
}: CourseAutocompleteProps) {
  const { user } = useAuth();
  const [query, setQuery] = useState("");
  const [suggestions, setSuggestions] = useState<any[]>([]);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [loading, setLoading] = useState(false);
  const [selectedCourse, setSelectedCourse] = useState<any>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    // Load course name if value is provided
    if (value && typeof value === 'number') {
      loadCourseName(value);
    } else if (value && typeof value === 'string' && value !== '') {
      const numValue = parseInt(value);
      if (!isNaN(numValue)) {
        loadCourseName(numValue);
      }
    }
  }, [value]);

  const loadCourseName = async (courseId: number) => {
    try {
      const course = await coursesAPI.getById(courseId);
      setSelectedCourse(course);
      setQuery(course.name || "");
    } catch (err) {
      console.error("Failed to load course:", err);
    }
  };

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

  const searchCourses = async (searchQuery: string) => {
    if (!searchQuery.trim()) {
      setSuggestions([]);
      return;
    }

    setLoading(true);
    try {
      const uniId = university_id || user?.university_id || undefined;
      const results = await coursesAPI.search(searchQuery, uniId);
      setSuggestions(results || []);
      setShowSuggestions(true);
    } catch (err) {
      console.error("Failed to search courses:", err);
      setSuggestions([]);
    } finally {
      setLoading(false);
    }
  };

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const newValue = e.target.value;
    setQuery(newValue);
    searchCourses(newValue);
    
    // Clear selection if user is typing
    if (selectedCourse) {
      setSelectedCourse(null);
      onChange(null);
    }
  };

  const handleSelectSuggestion = (course: any) => {
    setQuery(course.name || "");
    setSelectedCourse(course);
    onChange(course.id);
    setShowSuggestions(false);
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "ArrowDown") {
      e.preventDefault();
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
            searchCourses(query);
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
          {suggestions.map((course, index) => (
            <div
              key={course.id || index}
              className="p-2 hover:bg-gray-100 cursor-pointer border-b border-border last:border-b-0"
              onClick={() => handleSelectSuggestion(course)}
            >
              <div className="font-medium text-sm">{course.name}</div>
              {course.code && (
                <div className="text-xs text-muted">Code: {course.code} | Duration: {course.duration_years || 4} years</div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

