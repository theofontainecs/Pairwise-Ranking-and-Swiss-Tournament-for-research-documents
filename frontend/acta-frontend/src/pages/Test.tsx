import { Criterion, TestCriterion } from "@/types.ts";
import { Separator } from "@/components/ui/separator";
import { useState, useEffect } from "react";
import { History } from "@/components/test/history";
import { NewCriterionTest } from "@/components/test/newcriterion";
import { PromptCreation } from "@/components/test/promptcreation";
import { RankingComparison } from "@/components/test/rankingcomparison";


function Test() {
    const [idTest, setIdTest] = useState<number>();
    const [criteria, setCriteria] = useState<Criterion[]>([]);
    const [historyTests, setHistoryTests] = useState<TestCriterion[]>([]);

    useEffect(() => {
        const fetchCriteria = async () => {
            try {
                const response = await fetch("api/criteria");
                if (!response.ok) {
                    throw new Error('Failed to fetch criteria');
                }
                const data = await response.json();
                setCriteria(data);
            } catch (error) {
                console.error('Error fetching criteria:', error);
                setCriteria([]);
            }
        };

        const fetchHistoryTests = async () => {
            try {
                const response = await fetch("api/test/criteria");
                if (!response.ok) {
                    throw new Error('Failed to fetch test criteria');
                }
                const data = await response.json();
                setHistoryTests(Array.isArray(data) ? data : []);
            } catch (error) {
                console.error('Error fetching test criteria:', error);
                setHistoryTests([]);
            }
        };

        fetchCriteria();
        fetchHistoryTests();
    }, []);

    return (
        <div className="bg-background w-full my-4">
            <div className="container mx-auto flex flex-col items-center gap-6">
                <h1 className="text-4xl font-extrabold">Test des prompts</h1>
                <div className="w-full grid grid-cols-2 gap-4">
                    <History 
                    historyTests={historyTests} 
                    setHistoryTests={setHistoryTests} 
                    criteria={criteria} 
                    idTest={idTest}
                    setIdTest={setIdTest}
                    />
                    <NewCriterionTest 
                    criteria={criteria} 
                    historyTests={historyTests} 
                    setHistoryTests={setHistoryTests} 
                    setTestId={setIdTest}
                    />  
                </div>
                <Separator className="w-full"/>
                {idTest && (
                    <>
                        <h2 className="text-2xl font-bold">{criteria.find(c => c.id === historyTests.find(t => t.id === idTest)?.criterion_id)?.name}</h2>
                        <PromptCreation criteria={criteria} historyTests={historyTests} idTest={idTest} />
                        <RankingComparison idTest={idTest} criteria={criteria} historyTests={historyTests} />
                    </>
                )}
            </div>
        </div>
    );
}

export default Test;