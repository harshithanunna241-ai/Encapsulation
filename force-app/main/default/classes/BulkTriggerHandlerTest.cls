@IsTest
private class BulkTriggerHandlerTest {
    @IsTest
    static void bulkifiesAccountContactAndOpportunityTriggers() {
        List<Account> accounts = new List<Account>();
        for (Integer i = 0; i < 200; i++) {
            accounts.add(new Account(Name = 'Bulk Account ' + i));
        }

        Test.startTest();
        insert accounts;

        List<Contact> contacts = new List<Contact>();
        List<Opportunity> opportunities = new List<Opportunity>();
        for (Integer i = 0; i < 200; i++) {
            contacts.add(new Contact(
                LastName = 'Bulk Contact ' + i,
                AccountId = accounts[i].Id
            ));
            opportunities.add(new Opportunity(
                Name = 'Bulk Opportunity ' + i,
                StageName = 'Prospecting',
                CloseDate = Date.today().addDays(30),
                AccountId = accounts[i].Id
            ));
        }
        insert contacts;
        insert opportunities;
        Test.stopTest();

        System.assertEquals(200, [SELECT COUNT() FROM Account WHERE Name LIKE 'Bulk Account %']);
        System.assertEquals(200, [SELECT COUNT() FROM Contact WHERE LastName LIKE 'Bulk Contact %']);
        System.assertEquals(200, [SELECT COUNT() FROM Opportunity WHERE Name LIKE 'Bulk Opportunity %']);
    }

    @IsTest
    static void handlersAcceptEmptyLists() {
        BulkTriggerHandler.handleAccounts(new List<Account>());
        BulkTriggerHandler.handleContacts(new List<Contact>());
        BulkTriggerHandler.handleOpportunities(new List<Opportunity>());
        System.assert(true, 'Empty trigger collections should not throw.');
    }
}
