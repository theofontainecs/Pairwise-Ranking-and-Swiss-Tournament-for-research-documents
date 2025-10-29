import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "@radix-ui/react-collapsible";
import { ChevronsUpDown } from "lucide-react";
import { Button } from "./ui/button";
import {
    Table,
    TableBody,
    TableCaption,
    TableCell,
    TableHead,
    TableHeader,
    TableRow,
} from "./ui/table";
import { useState, useEffect } from "react";

export function TaskMenu(){
    const [testTasks, setTestTasks] = useState([
        {
          "id": 1,
          "name": "tetcece - round n°1",
          "description": "tournament",
          "creation_date": "2025-06-05T13:35:33.674249",
          "done": false,
          "criterion_id": 3
        }]);
    const [tournamentTasks, setTournamentTasks] = useState([]);
    const [insertionTasks, setInsertionTasks] = useState([]);
    const fetchTestTasks = async ()=>{
        const response = await fetch("api/tasks/test?done=false");
        const data = await response.json();
        setTestTasks(data);
    }

    const fetchTournamentTasks = async ()=>{
        const response = await fetch("api/tasks/tournament?done=false");
        const data = await response.json();
        setTournamentTasks(data);
    }

    const fetchInsertionTasks = async ()=>{
        const response = await fetch("api/tasks/insertion?done=false");
        const data = await response.json();
        setInsertionTasks(data);
    }

    useEffect(()=>{
        fetchTestTasks();
        fetchTournamentTasks();
        fetchInsertionTasks();
    },[])

    return (
        <Collapsible className="w-full">
            <div className="w-full flex items-center justify-between p-2 border-b">
                <span className="text-lg font-bold">Tâches prochainement effectuées</span>
                <CollapsibleTrigger asChild>
                    <Button variant="ghost" size="sm" className="cursor-pointer">
                        <ChevronsUpDown className="h-5 w-5"/>
                    </Button>
                </CollapsibleTrigger>
            </div>
            <CollapsibleContent>
                <Table>
                    {testTasks.map((task) => {
                        return (
                            <TableRow key={task.id}>
                                <TableCell>{task.name}</TableCell>
                            </TableRow>
                        );
                    })}
                    <TableCaption>Tests effectués prochainement.</TableCaption>
                </Table>
                <Table>
                    <TableCaption>Tournois effectués prochainement.</TableCaption>
                </Table>
                <Table>
                    <TableCaption>Insertions effectuées prochainement.</TableCaption>
                </Table>
            </CollapsibleContent>
        </Collapsible>
    )
}
