import { FullDocumentWithScores, Score } from "@/types.ts";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "./ui/card";
import { File, ExternalLink } from "lucide-react";
import { CircleProgress } from "./circle_progress";
import { Button } from "./ui/button";

export function DocumentCard({ document }: { document: FullDocumentWithScores }) {
    return (
        <Card className="w-full">
            <CardHeader>
                <div className="flex justify-between">
                    <div>
                        <a href={`${document.metadata.url}`} target="_blank" rel="noopener noreferrer">
                            <CardTitle className="flex gap-1 items-center">
                                <File size={20}/>
                                    <span>{document.metadata.title === "" ? "Sans titre" : document.metadata.title}</span>
                            </CardTitle>
                        </a>
                        <CardDescription>
                            {document.publication.publisher &&
                                <>par <span className="italic">{document.publication.publisher}</span></>}
                        </CardDescription>
                    </div>
                    <a href={`https://rd-agri.fr/detail/DOCUMENT/${document.publication.original_id}`} target="_blank" rel="noopener noreferrer">
                        <Button variant="outline" size="sm" className="cursor-pointer">
                            <ExternalLink size={5}/>
                            Voir le détail
                        </Button>
                    </a>
                </div>
            </CardHeader>


            <CardContent className="flex justify-center items-end gap-10">
                <div className="flex justify-center gap-5 w-full overflow-x-auto">
                    {document.scores.length > 1 &&
                    <div className="flex flex-col gap-2 items-center text-center border-2 border-gray-400 rounded-sm p-2 bg-gray-200">
                        <CircleProgress value={parseFloat(document.average.toFixed(1))}/>
                        <span className="font-semibold">Moyenne</span>
                    </div>
                    }
                    {document.scores.map((score: Score, index: number) => (
                        <div key={`score-${score.criterion?.alias || index}-${score.score || 0}`}
                        className="flex flex-col gap-2 items-center text-center p-2">
                            <CircleProgress value={parseFloat(score.score.toFixed(1))}/>
                            <span className="font-semibold">{score.criterion.alias.replaceAll("_", " ").charAt(0)
                                .toUpperCase() + score.criterion.alias.replaceAll("_", " ").slice(1)}</span>
                        </div>
                    ))}
                </div>
            </CardContent>
        </Card>
    );
}
