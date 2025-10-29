import {
    Table,
    TableBody,
    TableCaption,
    TableCell,
    TableHead,
    TableHeader,
    TableRow,
} from "../ui/table";
import { Criterion, TestCriterion } from "@/types";
import { X } from "lucide-react";

export function History({
    historyTests,
    setHistoryTests,
    criteria,
    idTest,
    setIdTest,
}: {
    historyTests: TestCriterion[];
    setHistoryTests: (historyTests: TestCriterion[]) => void;
    criteria: Criterion[];
    idTest: number | undefined;
    setIdTest: (idTest: number | undefined) => void;
}) {
    return (
        <Table className="overflow-scroll max-h-[220px]">
            <TableCaption>Historique des tests effectués</TableCaption>
            <TableHeader>
                <TableRow>
                    <TableHead>Critère</TableHead>
                    <TableHead>Nom du test</TableHead>
                    <TableHead>Date</TableHead>
                </TableRow>
            </TableHeader>
            <TableBody>
                {historyTests.map((test) => (
                    <TableRow
                        key={`${test.criterion_id}-${test.name}-${test.creation_date}`}
                        onClick={() => {setIdTest(test.id);}}
                        className={`${idTest === test.id ? "text-blue-500" : ""}`}
                    >
                        <TableCell className="truncate max-w-[170px]" >
                            {criteria.find((c) => c.id === test.criterion_id)?.name}
                        </TableCell>
                        <TableCell>{test.name}</TableCell>
                        <TableCell>
                            {new Date(test.creation_date).toLocaleDateString()}
                        </TableCell>
                        <TableCell>
                            <X className="text-red-500 cursor-pointer" onClick={async () => {
                                const confirm = window.confirm("Voulez-vous vraiment supprimer ce test ?");
                                if (confirm) {
                                    await fetch(`api/test/criteria/${test.id}`, {
                                        method: "DELETE",
                                    });
                                    setHistoryTests(historyTests.filter((t) => t.id !== test.id));
                                    setIdTest(undefined);
                                }
                            }}/>
                        </TableCell>
                    </TableRow>
                ))}
            </TableBody>
        </Table>
    );
}
