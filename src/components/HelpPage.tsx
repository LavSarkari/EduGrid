"use client";

import { docsData } from "@/data/docs";
import { ChevronDown, ChevronUp, HelpCircle } from "lucide-react";
import { useState } from "react";

interface HelpPageProps {
  role: 'admin' | 'university_admin' | 'hod' | 'teacher';
}

export default function HelpPage({ role }: HelpPageProps) {
  // Filter docs: include 'all' and specific role
  const sections = docsData.filter(doc => doc.role === 'all' || doc.role === role);

  const [openSections, setOpenSections] = useState<Record<string, boolean>>({
    'intro': true, // Open intro by default
    'getting-started': true
  });

  const toggleSection = (id: string) => {
    setOpenSections(prev => ({
      ...prev,
      [id]: !prev[id]
    }));
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="flex items-center gap-3 mb-8">
        <div className="p-3 bg-blue-100 rounded-xl text-blue-600">
          <HelpCircle size={32} />
        </div>
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Help & Documentation</h1>
          <p className="text-gray-500">Guides and support for {role.replace('_', ' ')}s</p>
        </div>
      </div>

      <div className="space-y-4">
        {sections.map((section) => (
          <div key={section.id} className="card overflow-hidden">
            <button
              onClick={() => toggleSection(section.id)}
              className="w-full flex items-center justify-between p-4 bg-gray-50 hover:bg-gray-100 transition-colors text-left"
            >
              <h3 className="text-lg font-semibold text-gray-800">{section.title}</h3>
              {openSections[section.id] ? (
                <ChevronUp className="text-gray-500" />
              ) : (
                <ChevronDown className="text-gray-500" />
              )}
            </button>

            {openSections[section.id] && (
              <div className="p-6 border-t border-gray-100 prose prose-blue max-w-none">
                <div className="whitespace-pre-wrap text-gray-600 leading-relaxed">
                  {/* Simple rendering for now, can be enhanced with Markdown component if needed */}
                  {section.content.split('\n').map((line, i) => (
                    <p key={i} className="mb-2">{line}</p>
                  ))}
                </div>
              </div>
            )}
          </div>
        ))}
      </div>

      <div className="mt-8 p-6 bg-blue-50 rounded-xl border border-blue-100 text-center">
        <h3 className="font-semibold text-blue-900 mb-2">Need more help?</h3>
        <p className="text-blue-700 mb-4">
          Check out the full User Guide or contact support.
        </p>
        <a
          href="mailto:mail@lavsarkari.me"
          className="inline-flex items-center justify-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors font-medium"
        >
          Contact Support
        </a>
      </div>
    </div>
  );
}
