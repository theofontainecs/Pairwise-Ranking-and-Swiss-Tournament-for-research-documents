import { useEffect, useState } from "react";
import { Button } from "../ui/button";
import { Textarea } from "../ui/textarea";
import { Criterion, TestCriterion } from "@/types";

export function PromptCreation({
    criteria,
    historyTests,
    idTest
}: {
    criteria: Criterion[];
    historyTests: TestCriterion[];
    idTest: number;
}) {
    const currentTest = historyTests.filter(t => t.id === idTest)[0];
    const [newPromptSystem, setNewPromptSystem] = useState("");
    const [newPromptUser, setNewPromptUser] = useState("");
    
    const updateTestPrompts = async () => {
        currentTest.prompt_system = newPromptSystem;
        currentTest.prompt_user = newPromptUser;

        const body = JSON.stringify({
            criterion_id: currentTest?.criterion_id,
            name: currentTest?.name,
            prompt_system: newPromptSystem,
            prompt_user: newPromptUser,
        });

        await fetch(`api/test/criteria/${currentTest?.id}`, {
            method: "PUT",
            headers: {
                "Content-Type": "application/json",
            },
            body: body,
        });
    }

    useEffect(()=>{
        setNewPromptSystem(currentTest?.prompt_system);
        setNewPromptUser(currentTest?.prompt_user);
    },
    [idTest])

    return (
        <div className="w-full grid grid-cols-2 gap-4">
            <div className="flex flex-col gap-2">
                <h3 className="text-xl font-bold">Ancien prompt :</h3>
                <p className="font-bold">Prompt système :</p>
                <Textarea readOnly disabled value={criteria.find(
                    c => c.id === currentTest.criterion_id)?.prompt_system}></Textarea>
                <p className="font-bold">Question :</p>
                <Textarea readOnly disabled
                    value={criteria.find(c => c.id === currentTest?.criterion_id)?.prompt_user}></Textarea>
            </div>
            <div className="flex flex-col gap-2">
                <h3 className="text-xl font-bold">Nouveau prompt :</h3>
                <p className="font-bold">Prompt système :</p>
                <Textarea 
                onChange={(e) => setNewPromptSystem(e.target.value)}
                value={newPromptSystem}
                ></Textarea>
                <p className="font-bold">Question :</p>
                <Textarea 
                onChange={(e) => setNewPromptUser(e.target.value)}
                value={newPromptUser}
                ></Textarea>
                <Button className="cursor-pointer" onClick={updateTestPrompts}>Sauvegarder les prompts de test.</Button>
            </div>
        </div>
    );
}