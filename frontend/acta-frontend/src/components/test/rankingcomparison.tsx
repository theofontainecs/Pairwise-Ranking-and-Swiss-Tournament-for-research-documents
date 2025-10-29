import { useEffect, useState } from "react";
import { Button } from "../ui/button";
import { Command, CommandEmpty, CommandInput, CommandList, CommandItem } from "../ui/command";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "../ui/table";
import { Criterion, RankedDocument, SearchDocument, TestCriterion } from "@/types";
import { ExternalLink, X } from "lucide-react";


export function RankingComparison({
    idTest,
    criteria,
    historyTests,
}: {
    idTest: number;
    criteria: Criterion[];
    historyTests: TestCriterion[];
}) {
    const [searchDocumentQuery, setSearchDocumentQuery] = useState("");
    const [searchDocuments, setSearchDocuments] = useState<SearchDocument[]>([]);
    const [selectedDocuments, setSelectedDocuments] = useState<RankedDocument[]>([]);


    const fetchSearchDocuments = async () => {
        const response = await fetch(`api/documents/search?query=${searchDocumentQuery}&limit=5`);
        const data = await response.json();
        setSearchDocuments(data);
    };

    const fetchSelectedDocuments = async () => {
        const response = await fetch(`api/test/documents?test_id=${idTest}`);
        const data = await response.json();
        
        const sortedData = data.sort((a: { score: { score: number } }, b: { score: { score: number } }) => b.score.score - a.score.score);
        setSelectedDocuments(sortedData);
    }

    const addSelectedDocument = async (document: SearchDocument) => {
        if (selectedDocuments.filter((selectedDoc)=>selectedDoc.document_id==document.id).length == 0) {
            await fetch(`api/test/documents`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    document_id: document.id,
                    test_id: idTest,
                }),
            });
        }
        fetchSelectedDocuments();
    };

    const createTest = async (name: string, test_id: number) => {
        if (selectedDocuments.length > 0) {
            await fetch(`api/tasks/test`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    name: name,
                    test_id: test_id,
                }),
            });
        }
    }

    useEffect(() => {
        fetchSearchDocuments();
    }, [searchDocumentQuery]);

    useEffect(() => {
        fetchSelectedDocuments();
    }, [idTest]);

    return (
        <>
            <Command className="rounded-lg border shadow-md md:min-w-[450px]">
                <CommandInput placeholder="Ajouter un document par son nom ou url"
                              onValueChange={(value) => {
                                  setSearchDocumentQuery(value);
                              }}
                />
                <CommandList>
                    <CommandEmpty>Aucun document trouvé.</CommandEmpty>
                    {searchDocuments.map((document) => (
                        <CommandItem
                        key={document.id}
                        value={document.title + " " + document.url + " " + document.id}
                        >
                            <span 
                            onClick={() => {
                                addSelectedDocument(document);
                            }}>{document.title ? document.title : document.url}</span>
                            <a href={document.url} target="_blank">
                                <ExternalLink size={5}/>
                            </a>
                        </CommandItem>
                    ))}
                </CommandList>
            </Command>
            <div className="w-full grid grid-cols-2 gap-4">
                <h3 className="text-center">Classement initial du critère</h3>
                <h3 className="text-center">Classement avec les nouveaux prompts</h3>
                <Table>
                    <TableHeader>
                        <TableRow>
                            <TableHead>Rang</TableHead>
                            <TableHead>Document</TableHead>
                            <TableHead>Note</TableHead>
                        </TableRow>
                    </TableHeader>
                    <TableBody>
                        { selectedDocuments.map((document, index) => (
                            <TableRow key={document.document_id}>
                                <TableCell>{index + 1}</TableCell>
                                <TableCell>{document.document.title}                             
                                    <a href={document.document.url} target="_blank">
                                <ExternalLink size={5}/>
                            </a></TableCell>
                                <TableCell>{document.score.score.toFixed(2)}</TableCell>
                                <TableCell>
                                    <X className="text-red-500 cursor-pointer" onClick={async () => {     
                                        await fetch(`/api/test/documents?test_id=${idTest}&document_id=${document.document_id}`, {
                                            method: "DELETE",
                                        });
                                        setSelectedDocuments(selectedDocuments.filter((selectedDoc)=>selectedDoc.document_id != document.document_id))
                                    }}/>
                                </TableCell>
                            </TableRow>
                        ))}
                    </TableBody>
                </Table>
                <Table>
                    <TableHeader>
                        <TableRow>
                            <TableHead>Rang</TableHead>
                            <TableHead>Document</TableHead>
                        </TableRow>
                    </TableHeader>
                    <TableBody>
                    </TableBody>
                </Table>
                <Button 
                className="col-span-2"
                onClick={()=>{
                    const confirmationText = "Êtes-vous sûr de vouloir lancer ce test ?\nLes calculs seront effectués dans la nuit et le résultat sera disponible demain."
                    const confirm = window.confirm(confirmationText)
                    if (confirm) {
                        createTest(historyTests.filter((test)=>test.id==idTest)[0].name, idTest)
                    }
                }}
                >Lancer le test.</Button>
                <Button variant="destructive" className="col-span-2">
                    Garder les nouveaux prompts pour {criteria.find(c => c.id === idTest)?.name}. Nécessite
                    beaucoup de ressources.
                </Button>
            </div>
        </>
    );
}
