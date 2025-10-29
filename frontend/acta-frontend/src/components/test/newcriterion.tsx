import { Plus } from "lucide-react";
import { Button } from "../ui/button";
import { Input } from "../ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "../ui/select";
import { Criterion, TestCriterion } from "@/types";
import { useState } from "react";

export function NewCriterionTest({
    criteria,
    historyTests,
    setHistoryTests,
    setTestId,
}: {
    criteria: Criterion[];
    historyTests: TestCriterion[];
    setHistoryTests: (historyTests: TestCriterion[]) => void;
    setTestId: (testId: number) => void;
}) {
    const [newTestName, setNewTestName] = useState("");
    const [selectedCriterion, setSelectedCriterion] = useState<number | undefined>(undefined);
    
    const createNewCriterionTest = async () => {
        if (selectedCriterion && newTestName !== "") {
            const body = JSON.stringify({
                criterion_id: selectedCriterion,
                name: newTestName,
                prompt_system: "prompt_system",
                prompt_user: "prompt_user",
            });
            const response = await fetch(`api/test/criteria`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: body,
            });
            const data = await response.json();
            if (response.ok) {
                setHistoryTests([...historyTests, data]);
                setTestId(data.id);
                setNewTestName("");
            }
        }
    };

    return (
        <div className="flex flex-col gap-2 justify-center items-center">
            <Select onValueChange={(value) => setSelectedCriterion(Number(value))}>
                <SelectTrigger className="w-full">
                    <SelectValue placeholder="Sélectionner un critère" />
                </SelectTrigger>
                <SelectContent>
                    {criteria.map((criterion) => (
                        <SelectItem key={criterion.name} value={criterion.id.toString()}>
                            {criterion.name}
                        </SelectItem>
                    ))}
                </SelectContent>
            </Select>
            <Input 
            type="text" 
            placeholder="Nom du test" 
            onChange={(e) => setNewTestName(e.target.value)} 
            value={newTestName}
            onKeyDown={(e) => {
                if (e.key === "Enter") {
                    createNewCriterionTest();
                }
            }}
            />
            <Button
                className="w-full cursor-pointer"
                onClick={createNewCriterionTest}>
                <Plus />
                Nouveau test
            </Button>
        </div>
    );
}
