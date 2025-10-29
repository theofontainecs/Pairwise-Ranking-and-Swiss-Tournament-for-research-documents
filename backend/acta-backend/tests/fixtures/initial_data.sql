INSERT INTO library.publications (original_id, title, year, description, organisms, publisher, authors)
VALUES ('pub1', 'Publication 1', 2020, 'Description 1', ARRAY['Organism1'], 'Publisher1', ARRAY['Author1']),
       ('pub2', 'Publication 2', 2021, 'Description 2', ARRAY['Organism2'], 'Publisher2', ARRAY['Author2']);

INSERT INTO library.documents (id_publication, url, title, created_at, file_type, extraction_date, tournament_document,
                               content)
VALUES ((SELECT id FROM library.publications WHERE original_id = 'pub1'), 'http://example.com/doc1', 'Document 1',
        '2023-01-01', 'pdf', '2023-01-02', FALSE, 'Content of Document 1'),
       ((SELECT id FROM library.publications WHERE original_id = 'pub2'), 'http://example.com/doc2', 'Document 2',
        '2023-02-01', 'docx', '2023-02-02', TRUE, 'Content of Document 2');

INSERT INTO ranking.criterion (alias, name, prompt_system, prompt_user)
VALUES ('criterion1', 'Criterion 1', 'System Prompt 1', 'User Prompt 1'),
       ('criterion2', 'Criterion 2', 'System Prompt 2', 'User Prompt 2'),
       ('innovation_test', 'Innovation', 'Evaluate the innovation level of the document.',
        'How innovative is this document?'),
       ('feasibility_test', 'Feasibility', 'Evaluate the feasibility of the ideas presented in the document.',
        'How feasible are the ideas in this document?'),
       ('impact_test', 'Impact', 'Evaluate the potential impact of the document.',
        'What is the potential impact of this document?'),
       ('to_be_deleted', 'To Be Deleted', 'This criterion will be deleted.', 'This criterion will be deleted.');

-- Add test criteria for TestCriterion tests
INSERT INTO ab_test.test_criterion (criterion_id, name, prompt_system, prompt_user)
VALUES ((SELECT id FROM ranking.criterion WHERE alias = 'criterion1'), 'Test Criterion 1', 'Test System Prompt 1',
        'Test User Prompt 1'),
       ((SELECT id FROM ranking.criterion WHERE alias = 'criterion2'), 'Test Criterion 2', 'Test System Prompt 2',
        'Test User Prompt 2'),
       ((SELECT id FROM ranking.criterion WHERE alias = 'innovation_test'), 'Test Innovation',
        'Test innovation level evaluation', 'How innovative is this document test?'),
       ((SELECT id FROM ranking.criterion WHERE alias = 'criterion1'), 'Test To Be Deleted',
        'This test criterion will be deleted.', 'This test criterion will be deleted.');

INSERT INTO ranking.weighting (name)
VALUES ('Weighting 1'),
       ('Weighting 2');

INSERT INTO ranking.weighting_criterion (criterion_id, weighting_id, weight)
VALUES ((SELECT id FROM ranking.criterion WHERE alias = 'criterion1'),
        (SELECT id FROM ranking.weighting WHERE name = 'Weighting 1'), 1),
       ((SELECT id FROM ranking.criterion WHERE alias = 'criterion2'),
        (SELECT id FROM ranking.weighting WHERE name = 'Weighting 1'), 2),
       ((SELECT id FROM ranking.criterion WHERE alias = 'criterion1'),
        (SELECT id FROM ranking.weighting WHERE name = 'Weighting 2'), 4),
       ((SELECT id FROM ranking.criterion WHERE alias = 'criterion2'),
        (SELECT id FROM ranking.weighting WHERE name = 'Weighting 2'), 5);

INSERT INTO ranking.score_documents (document_id, criterion_id, score)
VALUES ((SELECT id FROM library.documents WHERE url = 'http://example.com/doc1'),
        (SELECT id FROM ranking.criterion WHERE alias = 'criterion1'), 10),
       ((SELECT id FROM library.documents WHERE url = 'http://example.com/doc1'),
        (SELECT id FROM ranking.criterion WHERE alias = 'criterion2'), 20),
       ((SELECT id FROM library.documents WHERE url = 'http://example.com/doc2'),
        (SELECT id FROM ranking.criterion WHERE alias = 'criterion1'), 30),
       ((SELECT id FROM library.documents WHERE url = 'http://example.com/doc2'),
        (SELECT id FROM ranking.criterion WHERE alias = 'criterion2'), 40);
