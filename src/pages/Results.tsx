
import React, { useState } from 'react';
import ResultsHeader from '@/components/Results/ResultsHeader';
import ResultsStats from '@/components/Results/ResultsStats';
import ResultsTabs from '@/components/Results/ResultsTabs';
import ResultsFooterInfo from '@/components/Results/ResultsFooterInfo';
import { Separator } from '@/components/ui/separator';

const Results = () => {
  const [selectedVersion, setSelectedVersion] = useState<string>("latest");
  const [comparisonMode, setComparisonMode] = useState<boolean>(false);
  const [showAIInsights, setShowAIInsights] = useState<boolean>(true);

  const mockVersions = [
    { id: "latest", label: "أحدث نتيجة", date: "2025-07-01 14:30" },
    { id: "v2", label: "النسخة 2", date: "2025-06-30 10:15" },
    { id: "v1", label: "النسخة الأولية", date: "2025-06-29 08:45" },
  ];

  return (
    <div className="flex-1 bg-gray-50">
      <div className="container mx-auto px-4 py-8">
        <div className="max-w-6xl mx-auto">
          <div className="bg-white shadow-sm rounded-lg p-6 mb-8">
            <ResultsHeader
              selectedVersion={selectedVersion}
              setSelectedVersion={setSelectedVersion}
              comparisonMode={comparisonMode}
              setComparisonMode={setComparisonMode}
              showAIInsights={showAIInsights}
              setShowAIInsights={setShowAIInsights}
              mockVersions={mockVersions}
            />
            <Separator className="my-6" />
            <ResultsStats />
          </div>
          <ResultsTabs
            showAIInsights={showAIInsights}
            setShowAIInsights={setShowAIInsights}
            comparisonMode={comparisonMode}
          />
          <ResultsFooterInfo />
        </div>
      </div>
    </div>
  );
};

export default Results;
